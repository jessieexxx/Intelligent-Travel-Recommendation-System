package com.bupt.pojo;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class Preference {
    private Integer preferenceId;
    private Integer userId;
    private String travelIntensity;
    private String travelStyle;
    private String travelPartner;
    private String travelGoal;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}