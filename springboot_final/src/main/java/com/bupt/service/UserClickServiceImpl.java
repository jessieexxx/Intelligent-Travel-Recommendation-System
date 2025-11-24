package com.bupt.service;

import com.bupt.mapper.UserClickMapper;
import com.bupt.pojo.UserClick;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class UserClickServiceImpl implements UserClickService{
    @Autowired
    private UserClickMapper userClickMapper;

    @Override
    public void recordClick(Long userId, Integer attractionId) {
        UserClick click = new UserClick();
        click.setUserId(userId);
        click.setAttractionId(attractionId);
        userClickMapper.insertUserClick(click);
    }
}
