//package com.bupt.filter;
//
//import com.bupt.utils.JWTUtils;
//import jakarta.servlet.*;
//import jakarta.servlet.annotation.WebFilter;
//import jakarta.servlet.http.HttpServletRequest;
//import jakarta.servlet.http.HttpServletResponse;
//
//import java.io.IOException;
//
////@WebFilter("/*")
//public class TokenFilter implements Filter {
//    @Override
//    public void doFilter(ServletRequest servletRequest, ServletResponse servletResponse, FilterChain filterChain) throws IOException, ServletException {
//        HttpServletResponse response = (HttpServletResponse) servletResponse;
//        HttpServletRequest request = (HttpServletRequest) servletRequest;
//
//        //1.获取请求路径
//        String path = request.getRequestURI();
//
//        //2.判断是否是登录请求，如果是，放行
//        if(path.contains("/login")){
//            filterChain.doFilter(servletRequest, servletResponse);
//            return;
//        }
//
//        //获取请求头中的token
//        String token = request.getHeader("token");
//
//        //4.判断Token是否存在，不存在则返回401让登录
//        if(token == null || token.isEmpty()){
//            response.getWriter().write("{\"code\":401,\"msg\":\"token不能为空\"}");
//            return;
//        }
//
//        //5.如果Token存在，则解析Token
//        try {
//            JWTUtils.parseToken(token);
//        } catch (Exception e) {
//            response.getWriter().write("{\"code\":401,\"msg\":\"token无效\"}");
//            return;
//        }
//
//        //6.如果Token有效，则放行
//        filterChain.doFilter(servletRequest, servletResponse);
//    }
//}
