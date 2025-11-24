package com.bupt.pojo;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class UserClick {
    private Long clickId;
    private Long userId;
    private Integer attractionId;
    private LocalDateTime createdTime;
}
