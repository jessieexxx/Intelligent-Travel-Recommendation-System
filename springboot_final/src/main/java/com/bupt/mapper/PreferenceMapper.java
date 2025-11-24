package com.bupt.mapper;


import com.bupt.pojo.Preference;
import org.apache.ibatis.annotations.Insert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;

@Mapper
public interface PreferenceMapper {

    @Select("SELECT * FROM user_preferences WHERE user_id = #{userId}")
    Preference getByUserId(Integer userId);

    @Insert("INSERT INTO user_preferences (user_id, travel_intensity, travel_style, travel_partner, travel_goal, create_time, update_time) " +
            "VALUES (#{userId}, #{travelIntensity}, #{travelStyle}, #{travelPartner}, #{travelGoal}, NOW(), NOW())")
    int insertPreference(Preference preference);

    @Update("UPDATE user_preferences SET travel_intensity = #{travelIntensity}, travel_style = #{travelStyle}, " +
            "travel_partner = #{travelPartner}, travel_goal = #{travelGoal}, update_time = NOW() WHERE user_id = #{userId}")
    int updatePreference(Preference preference);
}