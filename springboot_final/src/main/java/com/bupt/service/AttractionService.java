package com.bupt.service;

import com.bupt.pojo.Attraction;
import java.util.List;
import java.util.Map;

public interface AttractionService {
    List<Attraction> getAttractionsByFeatures(Map<String, Object> filters);
    List<Attraction> getAttractionsByPage(int page, int pageSize);
    void addHot(Integer id);
    void addRating(Integer id, float score);
}
