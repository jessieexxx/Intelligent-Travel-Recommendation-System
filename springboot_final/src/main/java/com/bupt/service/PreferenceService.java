package com.bupt.service;

import com.bupt.pojo.Preference;

public interface PreferenceService {
    Preference getPreferenceByUserId(Integer userId);
    boolean saveOrUpdatePreference(Preference preference);
}