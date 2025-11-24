package com.bupt;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.web.servlet.ServletComponentScan;

@ServletComponentScan//开启springboot对Servelet组件支持
@SpringBootApplication
public class TryFirstApplication {

    public static void main(String[] args) {
        SpringApplication.run(TryFirstApplication.class, args);
    }

}
