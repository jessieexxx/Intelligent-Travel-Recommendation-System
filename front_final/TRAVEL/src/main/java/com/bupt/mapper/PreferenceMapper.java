package com.bupt.mapper;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface PreferenceMapper {
    
    /**
     * 更新用户偏好
     */
    int updatePreference(@Param("userId") Long userId,
                        @Param("travelIntensity") String travelIntensity,
                        @Param("travelStyle") String travelStyle,
                        @Param("travelPartner") String travelPartner,
                        @Param("travelGoal") String travelGoal);
    
    /**
     * 插入用户偏好
     */
    int insertPreference(@Param("userId") Long userId,
                        @Param("travelIntensity") String travelIntensity,
                        @Param("travelStyle") String travelStyle,
                        @Param("travelPartner") String travelPartner,
                        @Param("travelGoal") String travelGoal);
} 