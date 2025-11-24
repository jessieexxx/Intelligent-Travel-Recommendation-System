package com.bupt.controller;

import com.bupt.pojo.Diary;
import com.bupt.pojo.PageRequest;
import com.bupt.pojo.Result;
import com.bupt.service.DiaryService;
import com.bupt.utils.JWTUtils;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/diary")
public class DiaryController {
    private final DiaryService diaryService;

    @Autowired
    public DiaryController(DiaryService diaryService) {
        this.diaryService = diaryService;
    }


    @PostMapping("/upload")
    public Result uploadImage(@RequestParam("file") MultipartFile file) {
        try {
            // 文件保存路径，可以改为云存储或本地路径
            String uploadDir = System.getProperty("user.dir") + "/uploads/";


            String originalFilename = file.getOriginalFilename();
            String filePath = uploadDir + UUID.randomUUID() + "_" + originalFilename;
            File dest = new File(filePath);

            // 创建目录
            dest.getParentFile().mkdirs();
            file.transferTo(dest);

            // 返回图片 URL（这里是相对路径）
            //String imageUrl = "/uploads/" + dest.getName();  // 前端通过这个地址访问图片
            String imageUrl = "/uploads/" + dest.getName();
            return Result.success(imageUrl);
        } catch (IOException e) {
            return Result.error("上传失败：" + e.getMessage());
        }
    }

    @PostMapping("/write")
    public Result writeDiary(HttpServletRequest request, @RequestBody Map<String, Object> diaryRequest) {
        String token = request.getHeader("token");

        try {
            Long userId = Long.parseLong(JWTUtils.getIdFromToken(token));
            String title = (String) diaryRequest.get("title");
            String content = (String) diaryRequest.get("content");
            String imageUrl = (String) diaryRequest.get("imageUrl");
            String contentZip = (String) diaryRequest.get("contentZip");



            // 景点列表
            List<String> spots = (List<String>) diaryRequest.get("spots");

            if (title == null || content == null || title.isEmpty() || content.isEmpty()) {
                return Result.error("标题和内容不能为空");
            }

            Diary diary = diaryService.createDiary(userId, title,content ,imageUrl, spots, contentZip);
            return Result.success(diary);
        } catch (Exception e) {
            return Result.error("创建日记失败: " + e.getMessage());
        }
    }

    /**
     * 获取日记列表接口
     */
    @GetMapping("/list")
    public Result getDiaryList(HttpServletRequest request) {
        // 从header获取token（与拦截器一致）
        String token = request.getHeader("token");

        try {
            // 解析token获取用户ID
            String userIdStr = JWTUtils.getIdFromToken(token);
            Long userId = Long.parseLong(userIdStr);

            // 获取日记列表
            List<Diary> diaries = diaryService.getDiariesByUserId(userId);
            return Result.success(diaries);
        } catch (Exception e) {
            return Result.error("获取日记列表失败: " + e.getMessage());
        }
    }

    @PostMapping("/show")
    public Result showDiaries(@RequestBody PageRequest pageRequest) {
        try {
            int page = pageRequest.getPage();
            int pageSize = pageRequest.getPageSize();
            List<Diary> diaries = diaryService.getDiariesByPage(page, pageSize);
            return Result.success(diaries);
        } catch (Exception e) {
            e.printStackTrace();
            return Result.error("获取日记失败：" + e.getMessage());
        }
    }

    //打分
    @PostMapping("/rate")
    public Result rateDiary(@RequestBody Map<String, Object> request) {
        try {
            Long diaryId = ((Number) request.get("diaryId")).longValue();
            float rating = ((Number) request.get("rating")).floatValue();

            boolean success = diaryService.rateDiary(diaryId, rating);
            if (success) {
                return Result.success("评分成功");
            } else {
                return Result.error("评分失败，参数有误或日记不存在");
            }
        } catch (Exception e) {
            e.printStackTrace();
            return Result.error("评分出错：" + e.getMessage());
        }
    }

    @PostMapping("/click")
    public Result clickDiary(@RequestParam Long diaryId) {
        boolean updated = diaryService.incrementDiaryHot(diaryId);
        if (updated) {
            return Result.success("热度已增加");
        } else {
            return Result.error("未找到对应日记或更新失败");
        }
    }
}