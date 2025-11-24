package com.bupt.service;

import com.bupt.pojo.Diary;

import java.util.List;

public interface DiaryService {
//    Diary createDiary(Long userId, String title, String content);
//    List<Diary> getDiariesByUserId(Long userId);
    // 创建日记（含图片）
    Diary createDiary(Long userId, String title, String content,String imageUrl, List<String> spots, String content_zip);

    // 获取用户的所有日记
    List<Diary> getDiariesByUserId(Long userId);

    public List<Diary> getDiariesByPage(int page, int pageSize);

    //日记打分
    public boolean rateDiary(Long diaryId, float userRating);

    boolean incrementDiaryHot(Long diaryId);
    Diary getDiaryById(Long diaryId);



}