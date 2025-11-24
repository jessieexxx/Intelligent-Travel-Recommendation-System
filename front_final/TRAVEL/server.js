const express = require('express');
const path = require('path');

const app = express();
const PORT = 3000;

// 设置静态文件目录
app.use(express.static(path.join(__dirname, 'public')));

// 为每个页面设置路由
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'login.html'));
});

app.get('/route', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'route.html'));
});

app.get('/diary', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'diary.html'));
});

app.get('/search', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'search.html'));
});

app.get('/recommend', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'recommend.html'));
});

app.get('/login', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'login.html'));
});

// 其他页面的路由可以按需添加

// 启动服务器
// app.listen(PORT, () => {
//   console.log(`Server is running on http://localhost:${PORT}`);
// }); 

app.listen(3000, '0.0.0.0', () => {
  console.log("Server is running on http://0.0.0.0:3000");
});
