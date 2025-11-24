package com.bupt.service;

import com.bupt.mapper.UserMapper;
import com.bupt.pojo.LoginInfo;
import com.bupt.pojo.User;
import com.bupt.utils.JWTUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class UserServiceImpl implements UserService {


    @Autowired
    private UserMapper userMapper;

    @Override
    public String register(String username, String password) {
        if (userMapper.findByUsername(username) != null) {
            return "用户名已存在";
        }
        User newUser = new User(null, username, password,null);
        return userMapper.insert(newUser) > 0 ? "OK" : "FAIL";
    }

    @Override
    public String login(User user) {
        User u = userMapper.findByUsernameAndPassword(user.getUsername(), user.getPassword());
        return u != null ? "OK" : "FAIL";
    }

    @Override
    public User findByUsernameAndPassword(String username, String password) {
        return userMapper.findByUsernameAndPassword(username, password);
    }

    @Override
    public LoginInfo login_JWT(User user) {
        //调用mapper接口，根据用户名和密码插叙信息
        User u = userMapper.selectByUsernameAndPassword(user);

        //判断是否存在
        if(u != null){
            return new LoginInfo(u.getId(), u.getUsername(), u.getName(), JWTUtils.generateToken(u.getId().toString(), u.getUsername()));
        }

        //不存在返回null
        return null;
    }

    @Override
    public String findUsernameById(Integer userId) {
        return userMapper.findUsernameById(userId);
    }
}
