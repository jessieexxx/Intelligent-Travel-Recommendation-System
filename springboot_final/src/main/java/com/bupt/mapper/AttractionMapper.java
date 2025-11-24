package com.bupt.mapper;

import com.bupt.pojo.Attraction;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Update;

import java.util.List;

@Mapper
public interface AttractionMapper {
    List<Attraction> selectAttractionsByFeatures(
            @Param("type") String type,
            @Param("price") String price,
            @Param("recommendedDuration") String recommendedDuration,
            @Param("suitableFor") String suitableFor,
            @Param("petFriendly") Boolean petFriendly,
            @Param("openingHours") String openingHours,
            @Param("theme") String theme,
            @Param("offset") int offset,
            @Param("pageSize") int pageSize
    );

    List<Attraction> selectAttractionsByPage(@Param("offset") int offset, @Param("pageSize") int pageSize);

    // 热度 +1
    @Update("UPDATE attractions SET hot = IFNULL(hot, 0) + 1 WHERE id = #{id}")
    void incrementHot(@Param("id") Integer id);

    // 更新评分：rating = (rating * rating_num + newRating) / (rating_num + 1)，rating_num + 1
    @Update("""
        UPDATE attractions
        SET 
            rating = (IFNULL(rating, 0) * IFNULL(rating_num, 0) + #{score}) / (IFNULL(rating_num, 0) + 1),
            rating_num = IFNULL(rating_num, 0) + 1
        WHERE id = #{id}
    """)
    void updateRating(@Param("id") Integer id, @Param("score") float score);
}
