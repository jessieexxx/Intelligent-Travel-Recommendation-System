package com.bupt.service;

import com.bupt.mapper.DiaryMapper;
import com.bupt.pojo.Diary;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class DiaryServiceImpl implements DiaryService {


    private final DiaryMapper diaryMapper;

    @Autowired
    public DiaryServiceImpl(DiaryMapper diaryMapper) {
        this.diaryMapper = diaryMapper;
    }

    @Override
    @Transactional
    public Diary createDiary(Long userId, String title,String content, String imageUrl, List<String> spots, String contentZip) {
        Diary diary = new Diary();
        diary.setUserId(userId);
        diary.setTitle(title);
        diary.setContent(content);
        diary.setImageUrl(imageUrl);
        diary.setSpots(spots);
        diary.setContentZip(contentZip);
        diaryMapper.insertDiary(diary);
        return diary;
    }

    @Override
    public List<Diary> getDiariesByUserId(Long userId) {
        return diaryMapper.selectDiariesByUserId(userId);
    }

    public List<Diary> getDiariesByPage(int page, int pageSize) {
        int offset = (page - 1) * pageSize;
        List<Diary> diaries = diaryMapper.selectDiariesByPage(offset, pageSize);
        // 可选：反序列化 spots 字段（JSON -> List<String>），也可用 @JsonDeserialize 注解自动完成
        for (Diary diary : diaries) {
            String spotsJson = diary.getSpotsRaw();  // spotsRaw 是映射字段名
            if (spotsJson != null && !spotsJson.isEmpty()) {
                try {
                    ObjectMapper mapper = new ObjectMapper();
                    List<String> spots = mapper.readValue(spotsJson, new TypeReference<List<String>>() {});
                    diary.setSpots(spots);
                } catch (Exception e) {
                    e.printStackTrace();
                }
            }
        }
        return diaries;
    }

    //日记打分
    public boolean rateDiary(Long diaryId, float userRating) {
        if (userRating < 0 || userRating > 5) return false;

        Diary diary = diaryMapper.selectRatingInfo(diaryId);
        if (diary == null) return false;

        float oldRating = diary.getRating();
        int oldCount = diary.getRating_num();

        float newRating = (oldRating * oldCount + userRating) / (oldCount + 1);
        int newCount = oldCount + 1;

        diaryMapper.updateRating(diaryId, newRating, newCount);
        return true;
    }

    @Override
    public boolean incrementDiaryHot(Long diaryId) {
        return diaryMapper.incrementHot(diaryId) > 0;
    }

    @Override
    public Diary getDiaryById(Long diaryId) {
        return diaryMapper.selectDiaryById(diaryId);
    }


}