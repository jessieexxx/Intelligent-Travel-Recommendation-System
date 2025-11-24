package com.bupt.service;

import com.bupt.pojo.LoginInfo;
import com.bupt.pojo.User;

public interface UserService {
    String register(String username, String password);             // 注册
    String login(User user);                // 登录
    User findByUsernameAndPassword(String username, String password);
    //String login(User user);// 查询用户

    LoginInfo login_JWT(User user);

    String findUsernameById(Integer userId);
}
