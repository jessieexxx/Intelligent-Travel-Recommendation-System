package com.bupt.service;

import com.bupt.mapper.AttractionMapper;
import com.bupt.pojo.Attraction;
import com.bupt.service.AttractionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.Map;

@Service
public class AttractionServiceImpl implements AttractionService {

    @Autowired
    private AttractionMapper attractionMapper;

    @Override
    public List<Attraction> getAttractionsByFeatures(Map<String, Object> filters) {
        String type = (String) filters.getOrDefault("type", "室内");
        String price = (String) filters.getOrDefault("price", "免费");
        String recommendedDuration = (String) filters.getOrDefault("recommendedDuration", "半天");
        String suitableFor = (String) filters.getOrDefault("suitableFor", "情侣");
        Boolean petFriendly = (Boolean) filters.getOrDefault("petFriendly", true);
        String openingHours = (String) filters.getOrDefault("openingHours", "全天");
        String theme = (String) filters.getOrDefault("theme", "自然风光");

        // 分页参数：页码和每页大小
        int page = (int) filters.getOrDefault("page", 1);
        int pageSize = (int) filters.getOrDefault("pageSize", 10);

        int offset = (page - 1) * pageSize;
        return attractionMapper.selectAttractionsByFeatures(
                type, price, recommendedDuration, suitableFor,
                petFriendly, openingHours, theme, offset, pageSize
        );
    }
    public List<Attraction> getAttractionsByPage(int page, int pageSize) {
        int offset = (page - 1) * pageSize;
        return attractionMapper.selectAttractionsByPage(offset, pageSize);
    }

    @Override
    public void addHot(Integer id) {
        attractionMapper.incrementHot(id);
    }

    @Override
    public void addRating(Integer id, float score) {
        attractionMapper.updateRating(id, score);
    }
    // 新增方法：按访问热度获取景点
//    @Override
//    public List<Attraction> getAttractionsByPopularity(Integer limit) {
//        return attractionMapper.selectAttractionsByPopularity(limit);
//    }
}
