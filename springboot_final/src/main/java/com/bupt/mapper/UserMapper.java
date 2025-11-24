package com.bupt.mapper;

import com.bupt.pojo.User;
import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

@Mapper
public interface UserMapper {
    // 根据用户名查询用户（用于注册检查）
    @Select("SELECT * FROM user WHERE username = #{username}")
    User findByUsername(String username);

    // 插入新用户
    @Insert("INSERT INTO user (username, password) VALUES (#{username}, #{password})")
    int insert(User user);

    // 用户登录校验
    @Select("SELECT * FROM user WHERE username = #{username} AND password = #{password}")
    User findByUsernameAndPassword(String username, String password);

    /**
     * 根据用户名和密码查询用户信息
     */
    @Select("SELECT id,username,name FROM user WHERE username = #{username} AND password = #{password}")
    User selectByUsernameAndPassword(User user);

    @Select("SELECT username FROM user WHERE id = #{userId}")
    String findUsernameById(@Param("userId") Integer userId);
}
