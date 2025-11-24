package com.bupt.interceptor;

import com.bupt.utils.JWTUtils;
import io.jsonwebtoken.Claims;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;

/**
 * 令牌校验的拦截器
 */
@Slf4j
@Component
public class TokenInterceptor implements HandlerInterceptor {
    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {

        //1.获取请求路径
        String path = request.getRequestURI();

        //2.判断是否是登录请求，如果是，放行
        if(path.contains("/login") || path.contains("/register") ||( path.contains("/uploads")||( path.contains("/image")))){//不这么写掉图片就显示不了
            log.info("登录请求，放行");
            return true;
        }


        //获取请求头中的token
        String token = request.getHeader("token");

        //4.判断Token是否存在，不存在则返回401，跳转登录界面登录
        if(token == null || token.isEmpty()){
            response.getWriter().write("{\"code\":401,\"msg\":\"token不能为空\"}");
            return false;
        }

        //5.如果Token存在，则解析Token，校验失败则返回401状态码
        try {
            JWTUtils.parseToken(token);
        } catch (Exception e) {
            response.getWriter().write("{\"code\":401,\"msg\":\"token无效\"}");
            return false;
        }

        //6.如果Token有效，则放行
        return true;
    }

//            String path = request.getRequestURI();
//
//            // 登录和注册接口放行
//            if (path.contains("/login") || path.contains("/register")) {
//                return true;
//            }
//
//            // 获取token
//            String token = request.getHeader("token");
//            if (token == null || token.isEmpty()) {
//                response.setContentType("application/json;charset=UTF-8");
//                response.getWriter().write("{\"code\":401,\"msg\":\"token不能为空\"}");
//                return false;
//            }
//
//            try {
//                // ✅ 校验token合法性
//                Claims claims = JWTUtils.parseToken(token);
//
//                // ✅ 从 token 中提取 userId，注入 request 作用域中
//                String userId = claims.get("id", String.class); // 注意你存的是字符串类型
//                request.setAttribute("userId", userId); // 可以也存为 Long 类型：Long.parseLong(userId)
//
//                return true;
//
//            } catch (Exception e) {
//                response.setContentType("application/json;charset=UTF-8");
//                response.getWriter().write("{\"code\":401,\"msg\":\"token无效或已过期\"}");
//                return false;
//            }
//        }
}
