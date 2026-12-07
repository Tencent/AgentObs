package com.example.agentobs;

import com.tencentcloudapi.observability.springai.ClsObservability;
import io.micrometer.observation.ObservationRegistry;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class AgentObsApplication {

    public static void main(String[] args) {
        SpringApplication.run(AgentObsApplication.class, args);
    }

    @Bean(destroyMethod = "shutdown")
    public ClsObservability clsObservability(ObservationRegistry observationRegistry) {
        ClsObservability obs = ClsObservability.install();
        obs.registerOn(observationRegistry);
        return obs;
    }
}
