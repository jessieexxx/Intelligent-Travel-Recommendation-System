package com.bupt.controller;

import com.bupt.pojo.Result;
import com.bupt.pojo.User;
import com.bupt.service.UserService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class UserController {

    @Autowired
    private UserService userService;


    @PostMapping("/register")
    public Result register(@RequestBody Map<String, String> request) {
        String result = userService.register(request.get("username"), request.get("password"));
        if ("success".equals(result)) {
            return Result.success();
        } else {
            return Result.error(result);
        }
    }

    @PostMapping("/get-username")
    public Result getUsernameById(@RequestBody Map<String, Integer> request) {
        Integer userId = request.get("user_id");
        String username = userService.findUsernameById(userId);
        if (username != null) {
            return Result.success(username);
        } else {
            return Result.error("用户不存在");
        }
    }

}
