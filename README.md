# wuxing-mcp

八字四柱排盘 MCP server。给 AI 编码助手（Qoder / Claude 等支持 MCP 的环境）用的五行工具：输入公历时间，返回四柱八字、每柱五行、五行数量统计与所缺五行。

## 为什么做

排盘是起名与五行咨询的第一步，但通用 AI 模型干支推算经常出错。这个工具把「公历时间 → 四柱」固化成代码，AI 只需要调 tool，不再心算历法。

## 功能

- `bazi_chart(datetime_str)`：四柱八字 + 各柱五行 + 五行计数 + 缺失五行 + 生肖
- `wuxing_chars(text)`：干支字五行查询

## 快速开始（CLI，无依赖）

```bash
pip install -e .
python -m wuxing_mcp "1990-05-20 14:30"
python -m wuxing_mcp --chars 甲乙丙丁
```

## 接入 MCP

```bash
pip install -e ".[mcp]"
```

```json
{
  "mcpServers": {
    "wuxing-mcp": {
      "command": "python",
      "args": ["-m", "wuxing_mcp.mcp_server"]
    }
  }
}
```

## 算法与准确度（如实说明）

- **日柱**：以 2000-01-01 戊午日为锚点推算，任意日期准确（验证锚点：2024-01-01 = 甲子日）。
- **年柱/月柱**：按节气分界。v0.1 使用固定近似节气日期表（立春≈2月4日等），**交界日 ±1 天误差**——排盘结果落在节气交界日附近时请以万年历复核。天文级节气算法在路线图里。
- **时柱**：23:00 起子时；晚子时（23:00–24:00）日柱按当日、时干按次日推。

本工具输出仅为历法计算参考，不构成命理建议。

## License

MIT
