# MicroPython vs ulab性能对比测试
import time
import urandom

# 检测ulab库
try:
    from ulab import numpy as np
    ULAB_AVAILABLE = True
except ImportError:
    ULAB_AVAILABLE = False
    print("警告：ulab未安装，仅测试纯Python性能")

# ==================== 测试配置 ====================
ARRAY_SIZE = 1024   # 数组大小
LOOPS = 100         # 重复次数

# ==================== 纯Python测试 ====================
def test_pure_python():
    """测试纯Python列表运算性能"""
    # 生成测试数据
    int_a = [urandom.getrandbits(12) for _ in range(ARRAY_SIZE)]
    int_b = [urandom.getrandbits(12) for _ in range(ARRAY_SIZE)]
    float_a = [float(urandom.getrandbits(12)) for _ in range(ARRAY_SIZE)]
    float_b = [float(urandom.getrandbits(12)) for _ in range(ARRAY_SIZE)]
    
    results = {}
    
    # 整数加法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x + y for x, y in zip(int_a, int_b)]
    results['int_add'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 整数乘法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x * y for x, y in zip(int_a, int_b)]
    results['int_mul'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 浮点加法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x + y for x, y in zip(float_a, float_b)]
    results['float_add'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 浮点乘法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x * y for x, y in zip(float_a, float_b)]
    results['float_mul'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 位与运算
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x & y for x, y in zip(int_a, int_b)]
    results['bit_and'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 位移运算（左移2位）
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        [x << 2 for x in int_a]
    results['bit_shift'] = time.ticks_diff(time.ticks_ms(), t0)
    
    return results

# ==================== ulab测试 ====================
def test_ulab():
    """测试ulab.numpy数组运算性能"""
    if not ULAB_AVAILABLE:
        return None
    
    # 生成测试数据（与Python测试数据范围一致）
    int_a = np.array([urandom.getrandbits(12) for _ in range(ARRAY_SIZE)], dtype=np.int16)
    int_b = np.array([urandom.getrandbits(12) for _ in range(ARRAY_SIZE)], dtype=np.int16)
    float_a = np.array([float(urandom.getrandbits(12)) for _ in range(ARRAY_SIZE)], dtype=np.float)
    float_b = np.array([float(urandom.getrandbits(12)) for _ in range(ARRAY_SIZE)], dtype=np.float)
    
    results = {}
    
    # 整数加法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        int_a + int_b
    results['int_add'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 整数乘法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        int_a * int_b
    results['int_mul'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 浮点加法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        float_a + float_b
    results['float_add'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 浮点乘法
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        float_a * float_b
    results['float_mul'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 位与运算
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        int_a & int_b
    results['bit_and'] = time.ticks_diff(time.ticks_ms(), t0)
    
    # 位移运算（使用np.left_shift代替<<运算符）
    t0 = time.ticks_ms()
    for _ in range(LOOPS):
        np.left_shift(int_a, 2)  # 修正：使用函数替代运算符
    results['bit_shift'] = time.ticks_diff(time.ticks_ms(), t0)
    
    return results

# ==================== 主程序 ====================
print(f"{'='*55}")
print(f"测试配置: 数组大小={ARRAY_SIZE}, 循环次数={LOOPS}")
print(f"{'='*55}")

# 运行测试
py_results = test_pure_python()
ulab_results = test_ulab()

# 打印对比结果
print("\n性能对比结果:")
print(f"{'运算类型':<12} {'纯Python(ms)':<13} {'ulab(ms)':<10} {'加速比':<8}")
print("-" * 45)

for key in py_results:
    py_time = py_results[key]
    if ulab_results:
        ulab_time = ulab_results[key]
        speedup = py_time / ulab_time if ulab_time > 0 else float('inf')
        print(f"{key:<12} {py_time:<13} {ulab_time:<10} {speedup:<8.1f}x")
    else:
        print(f"{key:<12} {py_time:<13} {'N/A':<10} {'N/A':<8}")