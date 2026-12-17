# 空港校区 · 暮光漫游

桂林理工大学南宁分校空港校区的个人三维可视化作品。下载解压项目，用支持 WebGL 2 的浏览器打开 index.html。选择「构造」查看幕墙、连廊、体育馆及道路细节，选择「全校巡游」从南门出发。

[直接巡游](Konggang-Tour.html) · [光影漫游](Konggang.html) · [早期模型](Konggang-3D.html)

## 重新生成模型和网页

在项目根目录依次执行以下命令。需要 Python 3 和 Pillow。

~~~sh
python -m pip install Pillow
python src/model.py
python src/build.py
~~~

模型生成器写出 src/Konggang-Dusk.glb、场地和光照数据。首页优先加载建筑主体和道路，首帧显示后补充细节与光照。发布时请一起上传 index.html、生成的 scene-*.js 和 detail-*.js、src 和 views 目录。通过 HTTP 服务访问可自动加载高清贴图。GLB 可导入 Blender。实时环境反射和相机轨迹由网页实现。

校园布局根据参考图推算，建筑轮廓、尺寸及构造有艺术加工。校徽和校名取自[分校官网](https://nnfx.glut.edu.cn/images/logo.png)。展示素材由项目作者提供。Three.js 许可见 [three.LICENSE](src/three.LICENSE)。
