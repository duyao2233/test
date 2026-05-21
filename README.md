# 告白网页

浪漫告白单页，内置 **莫文蔚《慢慢喜欢你》** 原版伴奏（MP3 内嵌在 HTML 中）。

## 使用方式

```bash
python3 serve_confession.py
```

浏览器打开 http://127.0.0.1:8080/ ，或直接双击 `index.html`。

## 更新背景音乐

已安装 `musicdl` 时，可一键拉取网易源并重新内嵌：

```bash
pip3 install musicdl
python3 fetch_music.py
```

也可自行准备 `music/慢慢喜欢你.mp3`（莫文蔚原版），再执行：

```bash
python3 embed_bgm.py
```

## 说明

- 音乐文件仅供个人告白页面使用，请勿用于商业传播。
- 仓库中的 MP3 来自网易云公开接口下载，版权归原权利人所有。
