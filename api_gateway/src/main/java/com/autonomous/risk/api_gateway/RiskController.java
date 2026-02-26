package com.autonomous.risk.api_gateway;

import lombok.Data;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

@RestController
@RequestMapping("/api/risk")
@CrossOrigin(origins = "*")
public class RiskController {

    private static final org.slf4j.Logger logger = org.slf4j.LoggerFactory.getLogger(RiskController.class);
    private final RestTemplate restTemplate = new RestTemplate();

    @Value("${risk.engine.url:http://localhost:5001/api/risk/evaluate}")
    private String riskEngineUrl;

    @PostMapping("/evaluate")
    public ResponseEntity<Object> evaluateRisk(@RequestBody RiskInput input) {
        logger.info("Received risk evaluation request: {}", input);
        try {
            logger.info("Forwarding to Risk Engine: {}", riskEngineUrl);
            ResponseEntity<Object> response = restTemplate.postForEntity(riskEngineUrl, input, Object.class);
            logger.info("Received response from Risk Engine: {}", response.getStatusCode());
            return ResponseEntity.status(response.getStatusCode()).body(response.getBody());
        } catch (Exception e) {
            logger.error("Error communicating with Risk Engine", e);
            return ResponseEntity.internalServerError().body("Error communicating with Risk Engine: " + e.getMessage());
        }
    }

    @Data
    public static class RiskInput {
        private double v_e;
        private double v_e_sigma;
        private double v_rel;
        private double v_rel_sigma;
        private double d;
        private double d_sigma;
        private double tau;
        private double tau_sigma;
        private String weather;
        private double curvature;
    }
}
