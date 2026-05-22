# 思念纪念墙

双向留言纪念页，与告白主站分离，**不修改** `index.html` 等原始文件。

## 打开方式

**本地开发（仅纪念墙）：**

```bash
python3 serve_memory_wall.py
```

**生产推荐（告白 + 纪念墙同一端口）：**

```bash
python3 serve_love_site.py --port 8080
```

- 告白页：http://127.0.0.1:8080/
- 纪念墙：http://127.0.0.1:8080/memory-wall.html
- API：http://127.0.0.1:8080/api/wall

数据保存在 `data/wall.json`（服务器部署时为 `/root/love-test/data/wall.json`）。

## 文件

| 文件 | 说明 |
|------|------|
| `memory-wall.html` | 纪念墙页面 |
| `memory-wall.css` | 样式（延续告白页粉调） |
| `memory-wall.js` | 纸条、回信、筛选、本地存储与导入导出 |
| `serve_memory_wall.py` | 本地服务（端口 8081） |

## 使用说明

- **我 / 小薛**：发新纸条前选择身份；每条主纸条下可 **回信**，回信同样选身份。
- **筛选**：全部 / 我写的 / 小薛写的。
- **换设备**：用「导出备份」生成 JSON，在另一台浏览器「导入合并」即可叠在一起。
- 数据存在浏览器 `localStorage`（键名 `loveMemoryWall_v1`），清除站点数据会丢失，请偶尔导出备份。

## 从告白页进入

当前未改 `index.html`。可在浏览器收藏纪念墙地址，或双方约定链接；若之后要在告白页加「去纪念墙」入口，再说一声单独加链即可。
