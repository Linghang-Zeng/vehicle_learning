# 车辆学习

## 简介
这是我本人学习车辆运动学与动力学时的笔记与相关程序\
我从本科大三上期末开始自主学习，仓库内容会随着我个人的学习进度不断更新


## 仓库结构
```
车辆学习/
|----carsim/  # 存储carsim相关文件和数据
|----data/  # 存储一些分析数据
|    |----raw  # carsim原始csv数据
|    |----si  # 转换为国际标准单位的csv数据
|----matlab/  # 存储matlab/simulink的程序
|----python/  # 存放python程序
|    |----carsim  # 处理carsim相关数据
|    |----models  # 车辆运动学与动力学模型
|----车辆学习笔记/  # 笔记，注意分辨ai的笔记
|    |----ai制定的方案  # 都是ai做的规划与记录
|----.gitattributes  # 主要是解决windows和linux双系统间git的文本问题
|----.gitignore
|----README.md
|----AGENTS.md  # 不必关注，这是给ai的规则说明与记录，在双系统间保持ai统一性
```

## 环境
- python 3.12
- 安装依赖`pip install -r python/requirements.txt`
