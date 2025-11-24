function login() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    // 这里可以添加实际的登录验证逻辑
    if (username && password) {
        // 模拟登录成功
        localStorage.setItem('isLoggedIn', 'true');
        localStorage.setItem('username', username);
        window.location.href = 'main.html';
    } else {
        alert('请输入用户名和密码');
    }
}

function browseAsGuest() {
    // 设置访客模式
    localStorage.setItem('isLoggedIn', 'false');
    localStorage.setItem('username', 'guest');
    window.location.href = 'main.html';
} 