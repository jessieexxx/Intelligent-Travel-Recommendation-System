package com.bupt.UserController;

import com.bupt.mapper.UserMapper;
import com.bupt.service.UserServiceImpl;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

import static org.mockito.Mockito.when;


public class UserControllerTest {

    private UserMapper userMapper;
    private UserServiceImpl userService;
//    @Test
//    void register_Success() {
//        String username = "newUser";
//        String password = "newPassword";
//
//        when(userMapper.findByUsername(username)).thenReturn(null);
//        when(userMapper.insert(any(User.class))).thenReturn(1);
//
//        String result = userService.register(username, password);
//
//        assertEquals("OK", result);
//        verify(userMapper, times(1)).insert(any(User.class));
//    }


}
