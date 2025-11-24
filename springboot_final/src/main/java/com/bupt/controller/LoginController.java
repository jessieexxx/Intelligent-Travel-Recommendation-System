package com.bupt.controller;

import com.bupt.pojo.LoginInfo;
import com.bupt.pojo.Result;
import com.bupt.pojo.User;
import com.bupt.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/**
 * 登录Controller
 */
@RestController
public class LoginController {
    @Autowired
    private UserService userService;

    @PostMapping("/login")
    public Result login(@RequestBody User user){
        LoginInfo info = userService.login_JWT(user);
        return info != null ? Result.success(info) : Result.error("用户名或密码错误");
    }
}
