# MicroPython RP2040 固件（含ulab）

基于 MicroPython 官方源码及 ulab 科学计算库编译的 RP2040 固件。

## 项目说明

本固件基于以下开源项目构建：

| 项目 | 链接 | 说明 |
|------|------|------|
| MicroPython | https://github.com/micropython/micropython | 官方源码 |
| ulab | https://github.com/v923z/micropython-ulab | NumPy 兼容的高效数组计算库 |

## 编译环境

- **目标平台**: Raspberry Pi Pico (RP2040)
- **编译工具链**: `armhf` 交叉编译链
- **Flash 容量**: 16MB（官方默认仅识别 4MB，故自行编译）

## 使用说明

&gt; ⚠️ **声明**：本项目为个人自用，如有帮助深感荣幸，但暂无持续维护计划，敬请谅解。

### 固件烧录步骤

1. **进入烧录模式**
   - 按住 **BOOTSEL** 按钮不放
   - 将 Pico 通过 USB 连接至电脑（Windows / Linux / macOS 均可）
   - 连接后释放 **BOOTSEL** 按钮

2. **挂载设备**
   - 系统会自动识别并挂载名为 `RPI-RP2` 的大容量存储设备

3. **刷入固件**
   - 将编译好的 MicroPython `.uf2` 固件文件拖放至 `RPI-RP2` 卷
   - 设备会自动重启并开始运行 MicroPython

> 💡 **提示**：重启后，Pico 将以串口设备形式出现，可使用 Thonny、rshell 或 screen 等工具连接 REPL。

## 致谢

感谢 [MicroPython](https://github.com/micropython/micropython) 与 [ulab](https://github.com/v923z/micropython-ulab) 项目，让嵌入式开发对于业余爱好者来说变得简单有趣。

---

## 附录：ulab 性能测试代码

以下代码可用于验证 ulab 是否正确安装，并测试向量化计算相比纯 Python 的加速效果：

```python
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
