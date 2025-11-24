package com.bupt.mapper;

import com.bupt.pojo.UserClick;
import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface UserClickMapper {
    @Insert("INSERT INTO user_clicks(user_id, attraction_id, created_time) VALUES (#{userId}, #{attractionId}, NOW())")
    int insertUserClick(UserClick click);
}
