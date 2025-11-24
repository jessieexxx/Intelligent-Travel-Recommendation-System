package com.bupt.controller;

import com.bupt.pojo.Result;
import com.bupt.pojo.UserClick;
import com.bupt.service.UserClickService;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/clicks")
public class UserClickController {

    @Autowired
    private UserClickService userClickService;

    @PostMapping
    public Result recordClick(@RequestBody UserClick click) {
        try {
            userClickService.recordClick(click.getUserId(), click.getAttractionId());
            return Result.success("Click recorded successfully.");
        } catch (Exception e) {
            return Result.error("记录点击信息失败：" + e.getMessage());
        }
    }
}
//@Autowired
//private UserClickService userClickService;
//
//    @PostMapping
//    public String recordClick(@RequestBody UserClick click, HttpServletRequest request) {
//        try {
//            // ✅ 从 request 中获取拦截器注入的 userId
//            String userIdStr = (String) request.getAttribute("userId");
//            Long userId = Long.parseLong(userIdStr);
//
//            // ✅ 用 token 中提取出的 userId，而不是前端传的 userId
//            userClickService.recordClick(userId, click.getAttractionId());
//
//            return "Click recorded successfully.";
//        } catch (Exception e) {
//            return "Error: " + e.getMessage();
//        }
//    }
