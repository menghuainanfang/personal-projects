"""Check the same vector operation on the CPU and the first CUDA device."""
import numpy as np
import warp as wp


@wp.kernel
def square(values: wp.array(dtype=float), result: wp.array(dtype=float)):
    i = wp.tid()
    result[i] = values[i] * values[i]


if __name__ == '__main__':
    wp.init()
    data = np.arange(1024, dtype=np.float32)
    for name in ('cpu', 'cuda:0'):
        device = wp.get_device(name)
        source = wp.array(data, dtype=float, device=device)
        target = wp.empty_like(source)
        wp.launch(square, dim=len(data), inputs=[source], outputs=[target], device=device)
        np.testing.assert_array_equal(target.numpy(), data**2)
        print(f'{name} ({device.name}): {len(data)} squares verified')
