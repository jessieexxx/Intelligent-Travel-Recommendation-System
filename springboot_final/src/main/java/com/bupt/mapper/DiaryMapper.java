package com.bupt.mapper;

import com.bupt.pojo.Diary;
import org.apache.ibatis.annotations.*;

import java.util.List;

@Mapper
public interface DiaryMapper {

    // 插入一篇日记
    void insertDiary(Diary diary);

    // 查询用户的所有日记
    //List<Diary> selectDiariesByUserId(@Param("userId") Long userId);
    List<Diary> selectDiariesByUserId(Long userId);
    @Select("SELECT id,user_id, title, created_at, image_url,spots,content_zip,hot,rating FROM diary ORDER BY created_at DESC LIMIT #{offset}, #{pageSize}")
    List<Diary> selectDiariesByPage(@Param("offset") int offset, @Param("pageSize") int pageSize);

    //日记打分
    @Select("SELECT rating, rating_num FROM diary WHERE id = #{id}")
    @Results({
            @Result(property = "rating", column = "rating"),
            @Result(property = "rating_num", column = "rating_num")
    })
    Diary selectRatingInfo(@Param("id") Long id);

    @Update("UPDATE diary SET rating = #{rating}, rating_num = #{ratingNum} WHERE id = #{id}")
    void updateRating(@Param("id") Long id, @Param("rating") float rating, @Param("ratingNum") int ratingNum);

    @Update("UPDATE diary SET hot = hot + 1 WHERE id = #{id}")
    int incrementHot(@Param("id") Long id);

    // 如果你还没有这个方法，顺带加一个按 ID 查日记的
    @Select("SELECT * FROM diary WHERE id = #{id}")
    Diary selectDiaryById(@Param("id") Long id);
}