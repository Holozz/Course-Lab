package org.example.web;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

import java.util.Map;

@SpringBootApplication
public class WebApplication {
    public static void main(String[] args) {
        SpringApplication app = new SpringApplication(WebApplication.class);
        app.setDefaultProperties(Map.of("server.address", "127.0.0.1", "server.port", "8090"));
        app.run(args);
    }
}
