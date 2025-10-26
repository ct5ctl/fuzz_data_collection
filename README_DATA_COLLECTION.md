# AFLNet 数据采集功能

本修改为AFLNet添加了用于大模型训练的数据采集功能。当`is_state_sequence_interesting`函数返回true时（即发现新的有趣种子），系统会自动收集以下数据：

## 采集的数据

对于每个interesting seed，系统会保存：

1. **interesting_seed**: 当前发现的interesting种子数据
2. **selected_seed**: 用于生成interesting种子的原始种子数据  
3. **interesting_response**: interesting种子触发的服务器响应内容
4. **selected_response**: selected种子触发的服务器响应内容
5. **state_sequence**: 状态序列
6. **timestamp**: 采集时间戳

## 数据格式

数据以JSON格式保存在`<output_dir>/training_data/`目录下，每个文件名为`entry_XXXXXX.json`，其中XXXXXX是递增的条目ID。

### JSON结构示例

```json
{
  "entry_id": 1,
  "timestamp": 1234567890,
  "state_sequence": [1, 2, 3, 4],
  "state_count": 4,
  "interesting_seed": {
    "length": 1024,
    "data": "48656c6c6f20576f726c64..."
  },
  "selected_seed": {
    "length": 512,
    "data": "48656c6c6f20576f726c64..."
  },
  "interesting_response": {
    "length": 256,
    "data": "48656c6c6f20576f726c64..."
  },
  "selected_response": {
    "length": 128,
    "data": "48656c6c6f20576f726c64..."
  }
}
```

## 使用方法

### 1. 编译修改后的AFLNet

```bash
make clean
make
```

### 2. 运行AFLNet进行数据采集

```bash
./afl-fuzz -i input_dir -o output_dir -N tcp://127.0.0.1/8080 -P http -t 1000+ -- ./target_program
```

### 3. 检查采集的数据

```bash
# 查看训练数据目录
ls -la output_dir/training_data/

# 使用测试脚本分析数据
python3 test_data_collection.py output_dir
```

### 4. 处理数据用于机器学习训练

```bash
# 使用提供的处理脚本
python3 process_training_data.py output_dir
```

## 修改的文件

1. **aflnet.h**: 添加了数据结构和函数声明
2. **aflnet.c**: 实现了数据采集和保存函数
3. **afl-fuzz.c**: 在`update_state_aware_variables`函数中添加了数据采集逻辑

## 新增的函数

- `save_training_data_entry()`: 保存训练数据条目到JSON文件
- `get_seed_response()`: 通过重放种子获取服务器响应

## 数据用途

这些数据可以用于：

1. **大模型训练**: 训练网络协议模糊测试的AI模型
2. **行为分析**: 分析interesting种子和普通种子的差异
3. **响应模式学习**: 学习服务器对不同输入的模式响应
4. **状态转换建模**: 基于状态序列构建协议状态机模型

## 注意事项

1. 数据采集只在非dry_run模式下进行
2. 每个interesting seed都会生成一个独立的数据条目
3. 数据以十六进制格式存储，需要解码后使用
4. 建议定期清理旧数据以避免磁盘空间不足

## 性能影响

数据采集功能对AFLNet的性能影响很小：
- 只在发现interesting seed时触发
- 数据保存是异步的
- 不会影响正常的模糊测试流程

## 故障排除

如果数据采集不工作：

1. 检查`training_data`目录是否被创建
2. 确认AFLNet正在发现interesting seeds
3. 查看AFLNet的日志输出
4. 使用测试脚本验证数据格式

## 示例输出

```
🔍 AFLNet Data Collection Test
========================================
✅ Found 15 training data entries

📄 Analyzing entry_000001.json:
  Entry ID: 1
  Timestamp: 1234567890
  State Count: 4
  State Sequence: [1, 2, 3, 4]
  Interesting Seed Length: 1024
  Interesting Seed Data: 48656c6c6f20576f726c64...
  Selected Seed Length: 512
  Selected Seed Data: 48656c6c6f20576f726c64...
  Interesting Response Length: 256
  Interesting Response Data: 48656c6c6f20576f726c64...
  Selected Response Length: 128
  Selected Response Data: 48656c6c6f20576f726c64...

✅ Data collection appears to be working correctly!
```
