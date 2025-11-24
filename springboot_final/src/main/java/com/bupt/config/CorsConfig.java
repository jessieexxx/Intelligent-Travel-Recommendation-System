package com.bupt.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;
import org.springframework.web.filter.CorsFilter;

@Configuration
public class CorsConfig {
    @Bean
    public CorsFilter corsFilter() {
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        CorsConfiguration config = new CorsConfiguration();

        // 允许跨域的源
        config.addAllowedOrigin("http://localhost:3000"); // 前端开发服务器地址
        config.addAllowedOrigin("http://127.0.0.1:3000");
        config.addAllowedOrigin("http://10.29.111.158:3000");

        // 允许跨域的请求头
        config.addAllowedHeader("*");

        // 允许跨域的请求方法
        config.addAllowedMethod("*");

        // 允许携带cookie
        config.setAllowCredentials(true);

        // 暴露响应头
        config.addExposedHeader("*");

        source.registerCorsConfiguration("/**", config);
        return new CorsFilter(source);
    }
}