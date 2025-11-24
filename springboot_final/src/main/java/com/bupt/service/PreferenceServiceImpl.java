package com.bupt.service;

import com.bupt.mapper.PreferenceMapper;
import com.bupt.pojo.Preference;
import jakarta.annotation.Resource;
import org.springframework.stereotype.Service;

@Service
public class PreferenceServiceImpl implements PreferenceService {

    @Resource
    private PreferenceMapper preferenceMapper;

    @Override
    public Preference getPreferenceByUserId(Integer userId) {
        return preferenceMapper.getByUserId(userId);
    }

    @Override
    public boolean saveOrUpdatePreference(Preference preference) {
        Preference existing = preferenceMapper.getByUserId(preference.getUserId());
        if (existing == null) {
            return preferenceMapper.insertPreference(preference) > 0;
        } else {
            return preferenceMapper.updatePreference(preference) > 0;
        }
    }
}