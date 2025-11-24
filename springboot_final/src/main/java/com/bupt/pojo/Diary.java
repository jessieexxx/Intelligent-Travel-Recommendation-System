package com.bupt.pojo;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;

import java.time.LocalDateTime;
import java.util.Date;
import java.util.List;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class Diary {
    private Long id;
    private Long userId;
    private String title;
    private String content;
    //private Date createdAt;
    // 添加日期格式化和别名映射
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createdAt;
    private String imageUrl; // 图片

    private List<String> spots;  // 新增：景点列表，自动映射 JSON 字符串
    private int hot;
    private float rating;
    private int rating_num;
    private String contentZip;
    public List<String> getSpots() {
        return spots;
    }

    public void setSpots(List<String> spots) {
        this.spots = spots;
    }

    // 数据库中的 JSON 字符串（可加 @JsonIgnore）
    private String spotsRaw;

    public String getSpotsRaw() {
        return spotsRaw;
    }

    public void setSpotsRaw(String spotsRaw) {
        this.spotsRaw = spotsRaw;
    }
}