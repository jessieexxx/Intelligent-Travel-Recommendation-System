package com.bupt.controller;

import com.bupt.pojo.Attraction;
import com.bupt.pojo.PageRequest;
import com.bupt.pojo.Result;
import com.bupt.service.AttractionService;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/attractions")
public class AttractionController {

    @Autowired
    private AttractionService attractionService;

    @PostMapping("/recommend")
    public Result getAttractionsByFeatures(@RequestBody Map<String, Object> filters) {
        try {
            List<Attraction> attractions = attractionService.getAttractionsByFeatures(filters);
            return Result.success(attractions);
        } catch (Exception e) {
            e.printStackTrace(); // 控制台打印，方便调试
            return Result.error("获取景点列表失败: " + e.getMessage());
        }
    }

    @PostMapping("/show")
    public Result showAttractions(@RequestBody PageRequest pageRequest) {
        try {
            int page = pageRequest.getPage();
            int pageSize = pageRequest.getPageSize();
            List<Attraction> attractions = attractionService.getAttractionsByPage(page, pageSize);
            return Result.success(attractions);
        } catch (Exception e) {
            e.printStackTrace();
            return Result.error("获取景点列表失败: " + e.getMessage());
        }
    }


@GetMapping("/imageProxy")
public void proxyImage(@RequestParam(name = "url", required = true) String encodedUrl,
                       HttpServletResponse response) {
    try {
        // 防止 query 参数被截断
        String fullUrl = java.net.URLDecoder.decode(encodedUrl, java.nio.charset.StandardCharsets.UTF_8);

        URL imageUrl = new URL(fullUrl);
        HttpURLConnection connection = (HttpURLConnection) imageUrl.openConnection();
        connection.setRequestProperty("User-Agent", "Mozilla/5.0");
        connection.setRequestProperty("Referer", "https://www.qyer.com/"); // 关键：防盗链绕过

        response.setContentType(connection.getContentType());

        try (InputStream input = connection.getInputStream(); OutputStream output = response.getOutputStream()) {
            byte[] buffer = new byte[8192];
            int bytesRead;
            while ((bytesRead = input.read(buffer)) != -1) {
                output.write(buffer, 0, bytesRead);
            }
        }
    } catch (Exception e) {
        e.printStackTrace();
        response.setStatus(HttpServletResponse.SC_NOT_FOUND);
    }
}


    // 点击景点：hot++
    @PostMapping("/click")
    public Result clickAttraction(@RequestBody Map<String, Object> data) {
        Integer id = (Integer) data.get("id");
        if (id == null) {
            return Result.error("缺少景点ID");
        }

        attractionService.addHot(id);
        return Result.success("点击记录成功");
    }

    // 评分接口
    @PostMapping("/rate")
    public Result rateAttraction(@RequestBody Map<String, Object> data) {
        Integer id = (Integer) data.get("id");
        Double score = ((Number) data.get("score")).doubleValue(); // 保证类型正确

        if (id == null || score == null || score < 0 || score > 5) {
            return Result.error("无效的评分数据");
        }

        attractionService.addRating(id, score.floatValue());
        return Result.success("评分成功");
    }
}
