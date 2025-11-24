//package com.bupt.filter;
//
//import jakarta.servlet.*;
//import jakarta.servlet.annotation.WebFilter;
//
//import java.io.IOException;
//
////@WebFilter("/*")
//public class DemoFilter implements Filter {
//    //初始化方法
//    @Override
//    public void init(FilterConfig filterConfig) throws ServletException {
//        Filter.super.init(filterConfig);
//    }
//
//    //拦截到请求之后执行，会执行多次
//    @Override
//    public void destroy() {
//        Filter.super.destroy();
//    }
//
//    @Override
//    public void doFilter(ServletRequest servletRequest, ServletResponse servletResponse, FilterChain filterChain) throws IOException, ServletException {
//        System.out.println("拦截到了请求");
//        //放行
//        filterChain.doFilter(servletRequest, servletResponse);
//    }
//}
