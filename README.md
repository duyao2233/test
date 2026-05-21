# 告白网页

打开浪漫告白页面，内置背景音乐《慢慢喜欢你》，并带有互动小动画。

## 使用方式

```bash
python3 serve_confession.py
```

浏览器访问 `http://127.0.0.1:8080/`。

也可以直接双击打开 `index.html`（音乐已内嵌在页面中）。

## 替换为原版歌曲

若你有原版 MP3，可覆盖 `music/慢慢喜欢你.mp3` 后执行：

```bash
python3 embed_bgm.py
```

重新生成当前内置伴奏：

```bash
python3 generate_bgm.py
python3 embed_bgm.py
```
