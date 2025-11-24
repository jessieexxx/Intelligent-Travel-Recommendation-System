# Modular Web Design Project

## Project Structure

```
project/
│
├── index.html          # Main HTML file
├── styles.css          # Main CSS styles
├── favicon.ico         # Website favicon
├── README.md          # Project documentation
│
└── images/            # Image assets directory
    ├── logo.png
    ├── hero-bg.jpg
    └── module-icons/
        ├── icon1.png
        ├── icon2.png
        ├── icon3.png
        └── icon4.png
```

## Customization Guide

### 1. Content Customization

- Edit `index.html` to change:
  - Navigation menu items
  - Hero section content
  - Module titles and content
  - Footer information

### 2. Style Customization

- Edit `styles.css` to modify:
  - Colors (main color: #007bff)
  - Fonts
  - Spacing
  - Layout
  - Animations

### 3. Images

- Replace images in the `images` folder:
  - Add your logo as `logo.png`
  - Add hero background as `hero-bg.jpg`
  - Add module icons in `module-icons` folder

### 4. Favicon

- Replace `favicon.ico` with your own website icon

## Responsive Design

- The website is fully responsive
- Breakpoints:

  - Mobile: < 768px
  - Tablet: 768px - 1024px
  - Desktop: > 1024px

- 6.1 下午两点
  - 1.此版本更新了日记上传添加景点功能
  - 2.配置了配不同电脑上连接（用 config.js）
  - 3.更新了图片上传的连接（后端必须设置不拦截否则有 bug
