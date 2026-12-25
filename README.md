# Iso Soda

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

一台可以用滑块拆开的像素汽水贩卖机。先画一张 22 × 28 的平面像素图，再把图像按 2:1 像素比例沿对角线错开：正面往下、侧面向右上折起、顶面从一条线展开，平面就变成了等距立体像素画。

仓库既是成品，也是这套老像素画技法的参考实现：静态生成脚本、可交互网页、配色和步骤笔记都在这里。

<p align="center">
  <a href="examples/media/demo.mp4"><img src="examples/media/demo.gif" width="420" alt="一台平面像素汽水贩卖机按 2:1 对角错开成等距立体像素画"></a>
</p>

<p align="center">
  <a href="examples/media/demo.mp4"><strong>▶ 完整演示（MP4）</strong></a> · 2 秒 · 600 × 746 · 30 fps · <a href="examples/media/preview.png">关键帧</a>
</p>

![平面图、2:1 错开、等距像素画三步对比](examples/media/comparison.png)

## 三步

| 步骤 | 做法 | 关键点 |
| --- | --- | --- |
| 01 平面图 | 画出 22 × 28 的正面和右侧 10 像素宽的暗面 | 招牌、货架、取物口都在同一平面；先别考虑透视 |
| 02 2:1 错开 | 每向右 2 像素，正面下移 1 像素，侧面上移 1 像素 | 斜切在屏幕像素粒度上做，边缘才是细密阶梯，文字和货架不会断 |
| 03 等距完成 | 顶面从顶边展开，分好三面明暗，再加描边、木地板和投影 | 光从左上照：顶面最亮，正面居中，侧面最暗 |

## 交互演示

直接打开 [`index.html`](index.html)，拖动滑块在 0 到 1 之间看错开的全过程；点「播放折叠」会自动播放一遍。页面无外部依赖，也可以起一个本地服务器：

```bash
python3 -m http.server 8080
# http://localhost:8080/
```

![Iso Soda 交互页面](examples/media/index.jpg)

## 文件

```
index.html              交互演示：拖动滑块 / 播放折叠
src/generate.py         生成所有静态图和视频的脚本
STYLE.md                技法笔记：2:1 几何、三面明暗、配色、踩坑
examples/media/
  flat.png              平面图
  shear.png             错开 50% 的中间态
  isometric.png         最终等距图
  comparison.png        三步对比
  preview.png           动画关键帧
  demo.gif / demo.mp4   折叠动画
```

## 生成媒体

需要 Python 3.10+、Pillow，以及用于编码 MP4 的 ffmpeg：

```bash
python3 -m pip install pillow
python3 src/generate.py
```

脚本会重新生成 `examples/media/` 下的像素示例图和视频（`index.jpg` 是页面截图，不参与重新生成）。像素数据、调色板和几何参数都写在 `src/generate.py` 顶部。

## 技法笔记

完整的 2:1 公式、配色表、分面规则和容易踩的坑见 [STYLE.md](STYLE.md)。

## 来源与许可

老像素画技巧来自抖音[「若是叶睦降临」的老像素画技巧](https://v.douyin.com/7k7UQFSLses/)。本仓库的贩卖机图案、生成脚本、页面和媒体均为原创；原视频只作为技法参考，不随仓库分发。

Iso Soda is licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE), SPDX identifier `LicenseRef-MITNC-1.0`. This is a modified MIT license with the NO CLAUDE exclusion in Section 2, not the standard MIT license.
