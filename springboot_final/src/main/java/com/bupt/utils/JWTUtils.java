//package com.bupt.utils;
//
//import io.jsonwebtoken.Claims;
//import io.jsonwebtoken.Jwts;
//import io.jsonwebtoken.SignatureAlgorithm;
//import java.util.Date;
//import java.util.HashMap;
//import java.util.Map;
//
//public class JWTUtils {
//
//    // 签名密钥
//    private static final String SECRET_KEY = "UGlnZ3lXaXRoRG9nZ3k=";
//
//    // 过期时间（毫秒），12小时
//    private static final long EXPIRATION_TIME = 12 * 60 * 60 * 1000;
//
//    /**
//     * 生成JWT令牌
//     * @param id 用户ID
//     * @param username 用户名
//     * @return JWT令牌
//     */
//    public static String generateToken(String id, String username) {
//        Map<String, Object> claims = new HashMap<>();
//        claims.put("id", id);
//        claims.put("username", username);
//
//        return Jwts.builder()
//                .setClaims(claims) // 设置payload
//                .setIssuedAt(new Date()) // 设置签发时间
//                .setExpiration(new Date(System.currentTimeMillis() + EXPIRATION_TIME)) // 设置过期时间
//                .signWith(SignatureAlgorithm.HS256, SECRET_KEY) // 使用HS256算法和密钥签名
//                .compact();
//    }
//
//    /**
//     * 解析JWT令牌
//     * @param token JWT令牌
//     * @return Claims对象，包含payload中的所有声明
//     */
//    public static Claims parseToken(String token) {
//        return Jwts.parser()
//                .setSigningKey(SECRET_KEY) // 设置签名密钥
//                .parseClaimsJws(token)
//                .getBody();
//    }
//
//    /**
//     * 从令牌中获取用户ID
//     * @param token JWT令牌
//     * @return 用户ID
//     */
//    public static String getIdFromToken(String token) {
//        return parseToken(token).get("id", String.class);
//    }
//
//    /**
//     * 从令牌中获取用户名
//     * @param token JWT令牌
//     * @return 用户名
//     */
//    public static String getUsernameFromToken(String token) {
//        return parseToken(token).get("username", String.class);
//    }
//
//    /**
//     * 验证令牌是否过期
//     * @param token JWT令牌
//     * @return 是否过期
//     */
//    public static boolean isTokenExpired(String token) {
//        return parseToken(token).getExpiration().before(new Date());
//    }
//}

package com.bupt.utils;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.JwtException;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Component;

import javax.crypto.SecretKey;
import java.util.Date;
import java.util.HashMap;
import java.util.Map;

@Component
public class JWTUtils {

    // 使用更安全的密钥生成方式（推荐实际项目中从配置读取）
    private static final SecretKey SECRET_KEY = Keys.hmacShaKeyFor("UGlnZ3lXaXRoRG9nZ3lPbmVMaWZldGltZUFsbFRvZ2V0aGVyCg==".getBytes());

    // 过期时间（毫秒），12小时
    private static final long EXPIRATION_TIME = 12 * 60 * 60 * 1000;

    /**
     * 生成JWT令牌
     * @param id 用户ID
     * @param username 用户名
     * @return JWT令牌
     */
    public static String generateToken(String id, String username) {
        Map<String, Object> claims = new HashMap<>();
        claims.put("id", id);
        claims.put("username", username);

        return Jwts.builder()
                .claims(claims) // 新版API设置claims
                .issuedAt(new Date()) // 设置签发时间
                .expiration(new Date(System.currentTimeMillis() + EXPIRATION_TIME)) // 设置过期时间
                .signWith(SECRET_KEY) // 自动识别算法
                .compact();
    }

    /**
     * 解析JWT令牌
     * @param token JWT令牌
     * @return Claims对象
     * @throws JwtException 如果令牌无效或过期
     */
    public static Claims parseToken(String token) throws JwtException {
        return Jwts.parser()
                .verifyWith(SECRET_KEY) // 验证密钥
                .build()
                .parseSignedClaims(token) // 新版解析方法
                .getPayload();
    }

    /**
     * 从令牌中获取用户ID
     * @param token JWT令牌
     * @return 用户ID
     */
    public static String getIdFromToken(String token) {
        return parseToken(token).get("id", String.class);
    }

    /**
     * 从令牌中获取用户名
     * @param token JWT令牌
     * @return 用户名
     */
    public static String getUsernameFromToken(String token) {
        return parseToken(token).get("username", String.class);
    }

    /**
     * 验证令牌是否过期
     * @param token JWT令牌
     * @return 是否过期
     */
    public static boolean isTokenExpired(String token) {
        return parseToken(token).getExpiration().before(new Date());
    }

    public Long getUserIdFromToken(String token) {
        Claims claims = Jwts.parser()
                .setSigningKey(SECRET_KEY)
                .build()
                .parseSignedClaims(token) // 解析签名 Token（新版方法）
                .getPayload();            // 获取 Claims

        return Long.parseLong(claims.getSubject()); // 假设用户ID存储在subject中
    }
}