package com.bupt.service;

import com.bupt.mapper.UserMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest
public class UserServiceTest {
    @Autowired
    private UserMapper userMapper;
    @Autowired
    private UserServiceImpl userService;

    @Test
    void register_Success() {
        // 准备测试数据
        String username = "testUser2";
        String password = "testPass2";

        // 调用测试方法
        String result = userService.register(username, password);

        // 验证结果
        assertEquals("OK", result);
    }
}
