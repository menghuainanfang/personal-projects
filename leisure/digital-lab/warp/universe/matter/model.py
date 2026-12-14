"""Four independent 3D MLS-MPM domains in one CUDA launch."""
import numpy as np
import warp as wp

wp.set_module_options({"enable_backward": False, "max_unroll": 8})
G = 40
N = 24**3
DX = 0.05
DT = 0.00075
SUB = 10
I = wp.constant(wp.mat33(1.,0.,0., 0.,1.,0., 0.,0.,1.))


@wp.func
def weights(f: wp.vec3):
    a = wp.vec3(1.5)-f
    b = f-wp.vec3(1.0)
    c = f-wp.vec3(0.5)
    return wp.matrix_from_rows(0.5*wp.cw_mul(a,a), wp.vec3(0.75)-wp.cw_mul(b,b), 0.5*wp.cw_mul(c,c))


@wp.func
def address(m: int, base: wp.vec3, i: int, j: int, k: int):
    return ((m*G+int(base[0])+i)*G+int(base[1])+j)*G+int(base[2])+k


@wp.kernel
def scatter(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3),
            C: wp.array(dtype=wp.mat33), F: wp.array(dtype=wp.mat33),
            plastic: wp.array(dtype=float), grid: wp.array(dtype=wp.vec4)):
    p = wp.tid()
    m = p//N
    A = (I+DT*C[p])*F[p]
    J = wp.determinant(A)
    stress = wp.mat33()
    if m == 0:
        # Isotropic bulk pressure with no elastic shear memory.
        J = wp.clamp(J,0.65,1.4)
        A = I*wp.pow(J,1.0/3.0)
        stress = I*(140.0*(J-1.0))
    else:
        U,s,V = wp.svd3(A)
        mu = float(29.0)
        lam = float(45.0)
        if m == 2:
            # Limit deviatoric logarithmic strain by compressive strain.
            e = wp.vec3(wp.log(s[0]),wp.log(s[1]),wp.log(s[2]))
            tr = e[0]+e[1]+e[2]
            dev = e-wp.vec3(tr/3.0)
            b = wp.min(1.0,1.12*wp.max(-tr,0.0)/(wp.length(dev)+1.e-6))
            e = wp.vec3(wp.min(tr,0.0)/3.0)+b*dev
            s = wp.vec3(wp.exp(e[0]),wp.exp(e[1]),wp.exp(e[2]))
            mu = 52.0
            lam = 65.0
        if m == 3:
            for d in range(3):
                s[d] = wp.clamp(s[d],0.970,1.016)
            plastic[p] = wp.clamp(plastic[p]*J/(s[0]*s[1]*s[2]),0.6,1.1)
            hard = wp.exp(7.0*(1.0-plastic[p]))
            mu = 30.0*hard
            lam = 40.0*hard
        if m >= 2:
            A = U*wp.diag(s)*wp.transpose(V)
            J = wp.determinant(A)
        rot = U*wp.transpose(V)
        stress = 2.0*mu*(A-rot)*wp.transpose(A)+lam*J*(J-1.0)*I
    F[p] = A
    affine = C[p]-(4.0*DT/(DX*DX))*stress
    q = x[p]/DX
    base = wp.vec3(wp.floor(q[0]-0.5),wp.floor(q[1]-0.5),wp.floor(q[2]-0.5))
    f = q-base
    w = weights(f)
    for n in range(27):
        i,j,k = n//9,(n//3)%3,n%3
        weight = w[i,0]*w[j,1]*w[k,2]
        delta = wp.vec3(float(i),float(j),float(k))-f
        u = v[p]+affine*(delta*DX)
        wp.atomic_add(grid,address(m,base,i,j,k),weight*wp.vec4(u[0],u[1],u[2],1.0))


@wp.kernel
def update(grid: wp.array(dtype=wp.vec4), force: wp.vec3, target: int, gravity: float):
    n = wp.tid()
    a = grid[n]
    if a[3]>1.e-9:
        m = n//(G*G*G)
        u = wp.vec3(a[0],a[1],a[2])/a[3]
        u[1] -= DT*gravity
        if m==target or target==4:
            u += force*DT
        idx = wp.vec3i((n//(G*G))%G,(n//G)%G,n%G)
        if idx[1]<=3 and u[1]<0.0 and m>=2:
            friction = wp.max(0.,1.+0.85*u[1]/(wp.length(wp.vec2(u[0],u[2]))+1.e-6))
            u[0] *= friction
            u[2] *= friction
        for d in range(3):
            if (idx[d]<=3 and u[d]<0.0) or (idx[d]>=G-4 and u[d]>0.0):
                u[d] = 0.0
        grid[n] = wp.vec4(u[0],u[1],u[2],0.)
    else:
        grid[n] = wp.vec4()


@wp.kernel
def gather(grid: wp.array(dtype=wp.vec4), x: wp.array(dtype=wp.vec3),
           v: wp.array(dtype=wp.vec3), C: wp.array(dtype=wp.mat33)):
    p = wp.tid()
    q = x[p]/DX
    base = wp.vec3(wp.floor(q[0]-0.5),wp.floor(q[1]-0.5),wp.floor(q[2]-0.5))
    f = q-base
    w = weights(f)
    u = wp.vec3()
    B = wp.mat33()
    for n in range(27):
        i,j,k = n//9,(n//3)%3,n%3
        a = grid[address(p//N,base,i,j,k)]
        r = wp.vec3(float(i),float(j),float(k))-f
        vel = (w[i,0]*w[j,1]*w[k,2])*wp.vec3(a[0],a[1],a[2])
        u += vel
        B += wp.outer(vel,r)
    v[p] = u
    C[p] = B*(4.0/DX)
    pos = x[p]+DT*u
    for axis in range(3):
        pos[axis] = wp.clamp(pos[axis],0.145,1.805)
    x[p] = pos


class World:
    def __init__(self):
        wp.init()
        wp.set_device("cuda:0")
        self.grid = wp.zeros(4*G**3,dtype=wp.vec4)
        self.reset()

    def reset(self):
        q = np.indices((24,24,24)).reshape(3,-1).T-11.5
        q = q + np.random.default_rng(7).uniform(-0.10,0.10,q.shape)
        pos = q*DX/2+[0.975,1.35,0.975]
        self.x = wp.array(np.tile(pos,(4,1)),dtype=wp.vec3)
        self.v = wp.zeros(4*N,dtype=wp.vec3)
        self.C = wp.zeros(4*N,dtype=wp.mat33)
        self.F = wp.array(np.tile(np.eye(3),(4*N,1,1)),dtype=wp.mat33)
        self.plastic = wp.ones(4*N,dtype=float)
        self.frame = 0

    def step(self, force=(0.,0.,0.), target=4, gravity=9.8):
        for _ in range(SUB):
            self.grid.zero_()
            wp.launch(scatter,4*N,[self.x,self.v,self.C,self.F,self.plastic,self.grid])
            wp.launch(update,4*G**3,[self.grid,wp.vec3(*force),target,gravity])
            wp.launch(gather,4*N,[self.grid,self.x,self.v,self.C])
        self.frame += 1
