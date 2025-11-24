package com.bupt.pojo;

import lombok.Data;

import java.security.Timestamp;

@Data
public class Attraction {
    private Integer id;
    private String name; // 对应表中的景点名称字段
    private Integer hot; // 从varchar改为Integer
    private String province;
    private String imageUrl;
    private String description;
    private Float rating;

}