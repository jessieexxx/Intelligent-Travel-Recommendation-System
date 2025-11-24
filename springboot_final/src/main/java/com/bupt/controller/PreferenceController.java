package com.bupt.controller;

import com.bupt.pojo.Preference;
import com.bupt.pojo.Result;
import com.bupt.service.PreferenceService;
import com.bupt.utils.JWTUtils;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/preference")
public class PreferenceController {

    private final PreferenceService preferenceService;

    @Autowired
    public PreferenceController(PreferenceService preferenceService) {
        this.preferenceService = preferenceService;
    }

    /**
     * 保存或更新偏好接口
     */
    @PostMapping("/save")
    public Result saveOrUpdatePreference(HttpServletRequest request, @RequestBody Map<String, String> preferenceRequest) {
        String token = request.getHeader("token");

        try {
            String userIdStr = JWTUtils.getIdFromToken(token);
            Integer userId = Integer.parseInt(userIdStr);

            String travelIntensity = preferenceRequest.get("travelIntensity");
            String travelStyle = preferenceRequest.get("travelStyle");
            String travelPartner = preferenceRequest.get("travelPartner");
            String travelGoal = preferenceRequest.get("travelGoal");

            if (travelIntensity == null || travelStyle == null || travelPartner == null || travelGoal == null) {
                return Result.error("所有偏好项都不能为空");
            }

            Preference preference = new Preference();
            preference.setUserId(userId);
            preference.setTravelIntensity(travelIntensity);
            preference.setTravelStyle(travelStyle);
            preference.setTravelPartner(travelPartner);
            preference.setTravelGoal(travelGoal);

            boolean success = preferenceService.saveOrUpdatePreference(preference);
            return success ? Result.success("偏好保存成功") : Result.error("偏好保存失败");
        } catch (Exception e) {
            return Result.error("保存偏好失败: " + e.getMessage());
        }
    }

    /**
     * 获取用户偏好接口
     */
    @GetMapping("/get")
    public Result getPreference(HttpServletRequest request) {
        String token = request.getHeader("token");

        try {
            String userIdStr = JWTUtils.getIdFromToken(token);
            Integer userId = Integer.parseInt(userIdStr);

            Preference preference = preferenceService.getPreferenceByUserId(userId);
            if (preference != null) {
                return Result.success(preference);
            } else {
                return Result.error("未找到偏好设置");
            }
        } catch (Exception e) {
            return Result.error("获取偏好失败: " + e.getMessage());
        }
    }
}
