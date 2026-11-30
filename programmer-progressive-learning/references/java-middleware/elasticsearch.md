# Elasticsearch 渐进学习路径

## Level 1: SpringBoot中ES基础CRUD

### 项目配置
**pom.xml 依赖配置:**
```xml
<properties>
    <java.version>17</java.version>
    <spring-boot.version>3.2.0</spring-boot.version>
    <elasticsearch.version>8.11.0</elasticsearch.version>
</properties>

<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-elasticsearch</artifactId>
        <version>${spring-boot.version}</version>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
        <version>${spring-boot.version}</version>
    </dependency>
    <dependency>
        <groupId>org.projectlombok</groupId>
        <artifactId>lombok</artifactId>
        <version>1.18.30</version>
        <scope>provided</scope>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-test</artifactId>
        <version>${spring-boot.version}</version>
        <scope>test</scope>
    </dependency>
</dependencies>
```

**application.yml 配置:**
```yaml
server:
  port: 8080

spring:
  elasticsearch:
    uris: http://localhost:9200
    connection-timeout: 1s
    socket-timeout: 10s

logging:
  level:
    org.springframework.data.elasticsearch: DEBUG
    org.elasticsearch.client: DEBUG
```

### 完整代码示例
**实体类 (Product.java):**
```java
package com.example.elasticsearchdemo.model;

import lombok.Data;
import lombok.AllArgsConstructor;
import lombok.NoArgsConstructor;
import org.springframework.data.annotation.Id;
import org.springframework.data.elasticsearch.annotations.Document;
import org.springframework.data.elasticsearch.annotations.Field;
import org.springframework.data.elasticsearch.annotations.FieldType;

import java.time.LocalDateTime;

@Document(indexName = "products")
@Data
@AllArgsConstructor
@NoArgsConstructor
public class Product {
    @Id
    private String id;
    private String name;
    private Double price;
    private String description;

    @Field(type = FieldType.Date)
    private LocalDateTime createdAt;

    // 标准getter/setter方法由Lombok生成
}
```

**Repository接口:**
```java
package com.example.elasticsearchdemo.repository;

import com.example.elasticsearchdemo.model.Product;
import org.springframework.data.elasticsearch.repository.ElasticsearchRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ProductRepository extends ElasticsearchRepository<Product, String> {
    List<Product> findByNameContaining(String name);
    List<Product> findByPriceBetween(Double minPrice, Double maxPrice);
    List<Product> findByDescriptionContaining(String keyword);
}
```

**Service层:**
```java
package com.example.elasticsearchdemo.service;

import com.example.elasticsearchdemo.model.Product;
import com.example.elasticsearchdemo.repository.ProductRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class ProductService {
    private final ProductRepository productRepository;

    public Product saveProduct(Product product) {
        product.setCreatedAt(LocalDateTime.now());
        return productRepository.save(product);
    }

    public Optional<Product> getProductById(String id) {
        return productRepository.findById(id);
    }

    public List<Product> searchProductsByName(String keyword) {
        return productRepository.findByNameContaining(keyword);
    }

    public List<Product> searchProductsByPriceRange(Double minPrice, Double maxPrice) {
        return productRepository.findByPriceBetween(minPrice, maxPrice);
    }

    public List<Product> searchProductsByDescription(String keyword) {
        return productRepository.findByDescriptionContaining(keyword);
    }

    public void deleteProduct(String id) {
        productRepository.deleteById(id);
    }

    public List<Product> findAllProducts() {
        return productRepository.findAll();
    }
}
```

**Controller层:**
```java
package com.example.elasticsearchdemo.controller;

import com.example.elasticsearchdemo.model.Product;
import com.example.elasticsearchdemo.service.ProductService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/products")
@RequiredArgsConstructor
public class ProductController {
    private final ProductService productService;

    @PostMapping
    public ResponseEntity<Product> createProduct(@RequestBody Product product) {
        Product savedProduct = productService.saveProduct(product);
        return ResponseEntity.status(HttpStatus.CREATED).body(savedProduct);
    }

    @GetMapping("/{id}")
    public ResponseEntity<Product> getProduct(@PathVariable String id) {
        return productService.getProductById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping
    public ResponseEntity<List<Product>> getAllProducts() {
        List<Product> products = productService.findAllProducts();
        return ResponseEntity.ok(products);
    }

    @GetMapping("/search/name")
    public ResponseEntity<List<Product>> searchProductsByName(@RequestParam String keyword) {
        List<Product> products = productService.searchProductsByName(keyword);
        return ResponseEntity.ok(products);
    }

    @GetMapping("/search/price")
    public ResponseEntity<List<Product>> searchProductsByPriceRange(
            @RequestParam Double minPrice,
            @RequestParam Double maxPrice) {
        List<Product> products = productService.searchProductsByPriceRange(minPrice, maxPrice);
        return ResponseEntity.ok(products);
    }

    @GetMapping("/search/description")
    public ResponseEntity<List<Product>> searchProductsByDescription(@RequestParam String keyword) {
        List<Product> products = productService.searchProductsByDescription(keyword);
        return ResponseEntity.ok(products);
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteProduct(@PathVariable String id) {
        productService.deleteProduct(id);
        return ResponseEntity.noContent().build();
    }
}
```

**测试用例:**
```java
package com.example.elasticsearchdemo.repository;

import com.example.elasticsearchdemo.model.Product;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.data.elasticsearch.core.ElasticsearchRestTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@SpringBootTest
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
public class ProductRepositoryTest {

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private ElasticsearchRestTemplate elasticsearchRestTemplate;

    @BeforeAll
    static void beforeAll() {
        // 确保索引存在
        Product.class.getName();
    }

    @AfterEach
    void tearDown() {
        productRepository.deleteAll();
    }

    @Test
    @Order(1)
    void shouldSaveAndFindProductById() {
        // 准备数据
        Product product = new Product(
            UUID.randomUUID().toString(),
            "Laptop",
            999.99,
            "Gaming laptop with RTX graphics",
            LocalDateTime.now()
        );

        // 保存
        Product saved = productRepository.save(product);

        // 查询
        Optional<Product> found = productRepository.findById(saved.getId());

        // 验证
        Assertions.assertTrue(found.isPresent());
        Assertions.assertEquals("Laptop", found.get().getName());
        Assertions.assertEquals(999.99, found.get().getPrice());
        Assertions.assertNotNull(found.get().getCreatedAt());
    }

    @Test
    @Order(2)
    void shouldFindProductsByNameContaining() {
        // 准备测试数据
        Product laptop1 = new Product(
            UUID.randomUUID().toString(),
            "Gaming Laptop",
            1299.99,
            "High-performance gaming laptop",
            LocalDateTime.now()
        );

        Product laptop2 = new Product(
            UUID.randomUUID().toString(),
            "Business Laptop",
            899.99,
            "Lightweight business laptop",
            LocalDateTime.now()
        );

        Product phone = new Product(
            UUID.randomUUID().toString(),
            "Smartphone",
            699.99,
            "Latest smartphone model",
            LocalDateTime.now()
        );

        // 保存所有产品
        productRepository.save(laptop1);
        productRepository.save(laptop2);
        productRepository.save(phone);

        // 搜索包含"Laptop"的产品
        List<Product> results = productRepository.findByNameContaining("Laptop");

        // 验证
        Assertions.assertEquals(2, results.size());
        Assertions.assertTrue(results.stream().anyMatch(p -> p.getName().contains("Gaming")));
        Assertions.assertTrue(results.stream().anyMatch(p -> p.getName().contains("Business")));
    }

    @Test
    @Order(3)
    void shouldFindProductsByPriceRange() {
        // 准备测试数据
        Product cheap = new Product(
            UUID.randomUUID().toString(),
            "Budget Phone",
            299.99,
            "Affordable smartphone",
            LocalDateTime.now()
        );

        Product midRange = new Product(
            UUID.randomUUID().toString(),
            "Mid-range Tablet",
            499.99,
            "Good value tablet",
            LocalDateTime.now()
        );

        Product expensive = new Product(
            UUID.randomUUID().toString(),
            "Premium Laptop",
            1999.99,
            "High-end laptop",
            LocalDateTime.now()
        );

        // 保存所有产品
        productRepository.save(cheap);
        productRepository.save(midRange);
        productRepository.save(expensive);

        // 搜索价格在400-1000之间的产品
        List<Product> results = productRepository.findByPriceBetween(400.0, 1000.0);

        // 验证
        Assertions.assertEquals(1, results.size());
        Assertions.assertEquals("Mid-range Tablet", results.get(0).getName());
        Assertions.assertEquals(499.99, results.get(0).getPrice());
    }
}
```

### 启动类
```java
package com.example.elasticsearchdemo;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class ElasticsearchDemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(ElasticsearchDemoApplication.class, args);
    }
}
```

## Level 2: ES高级特性 (SpringBoot集成)

### Index管理与别名
```java
package com.example.elasticsearchdemo.service;

import co.elastic.clients.elasticsearch.indices.AliasAction;
import co.elastic.clients.elasticsearch.indices.AliasActions;
import co.elastic.clients.elasticsearch.indices.UpdateAliasesRequest;
import co.elastic.clients.elasticsearch.indices.UpdateAliasesResponse;
import co.elastic.clients.json.JsonData;
import org.springframework.data.elasticsearch.core.ElasticsearchRestTemplate;
import org.springframework.data.elasticsearch.core.document.Document;
import org.springframework.data.elasticsearch.core.index.AliasActionType;
import org.springframework.data.elasticsearch.core.index.AliasActions;
import org.springframework.data.elasticsearch.core.index.IndexOperations;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

@Service
public class IndexManagementService {
    private final ElasticsearchRestTemplate elasticsearchRestTemplate;

    public IndexManagementService(ElasticsearchRestTemplate elasticsearchRestTemplate) {
        this.elasticsearchRestTemplate = elasticsearchRestTemplate;
    }

    public void setupProductIndexWithAliases() {
        // 获取索引操作对象
        IndexOperations indexOps = elasticsearchRestTemplate.indexOps(Product.class);

        // 配置索引设置
        Document settings = Document.create();
        settings.put("index.number_of_shards", 3);
        settings.put("index.number_of_replicas", 1);
        settings.put("index.refresh_interval", "30s");
        settings.put("index.analysis.analyzer.default.tokenizer", "ik_max_word");

        // 配置映射
        Document mapping = Document.create();
        Map<String, Object> properties = new HashMap<>();

        Map<String, Object> nameMapping = new HashMap<>();
        nameMapping.put("type", "text");
        nameMapping.put("analyzer", "ik_max_word");
        nameMapping.put("search_analyzer", "ik_smart");
        properties.put("name", nameMapping);

        Map<String, Object> priceMapping = new HashMap<>();
        priceMapping.put("type", "double");
        properties.put("price", priceMapping);

        Map<String, Object> descriptionMapping = new HashMap<>();
        descriptionMapping.put("type", "text");
        descriptionMapping.put("analyzer", "ik_max_word");
        properties.put("description", descriptionMapping);

        Map<String, Object> dateMapping = new HashMap<>();
        dateMapping.put("type", "date");
        properties.put("createdAt", dateMapping);

        mapping.put("properties", properties);

        // 创建索引
        if (!indexOps.exists()) {
            indexOps.create(settings);
        }

        // 设置映射
        indexOps.putMapping(mapping);

        // 创建别名
        AliasActions aliasActions = new AliasActions();
        aliasActions.add(new AliasAction.Add("products", "products_write"));
        aliasActions.add(new AliasAction.Add("products", "products_read"));

        try {
            UpdateAliasesResponse response = elasticsearchRestTemplate.execute(client -> {
                return client.indices().updateAliases(
                    new UpdateAliasesRequest.Builder()
                        .actions(aliasActions.getActions())
                        .build()
                ).get();
            });

            System.out.println("Aliases created successfully: " + response.acknowledged());
        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new RuntimeException("Failed to create aliases", e);
        }
    }
}
```

### Rollover策略配置
```yaml
# application.yml 高级配置
spring:
  elasticsearch:
    indices:
      products:
        rollover:
          enabled: true
          policy:
            max_age: "30d"
            max_size: "50gb"
            max_docs: 10000000
          write_alias: "products_write"
          read_alias: "products_read"
```

```java
@Service
public class RolloverService {

    @Autowired
    private ElasticsearchRestTemplate elasticsearchRestTemplate;

    public void executeRollover() {
        try {
            // 检查是否需要rollover
            BooleanResponse shouldRollover = elasticsearchRestTemplate.execute(client -> {
                return client.indices().rollover(
                    new RolloverRequest.Builder()
                        .alias("products_write")
                        .conditions(Map.of(
                            "max_age", "30d",
                            "max_size", "50gb",
                            "max_docs", 10000000
                        ))
                        .dryRun(true)
                        .build()
                ).get();
            });

            if (shouldRollover.value()) {
                // 执行实际的rollover
                RolloverResponse response = elasticsearchRestTemplate.execute(client -> {
                    return client.indices().rollover(
                        new RolloverRequest.Builder()
                            .alias("products_write")
                            .build()
                    ).get();
                });

                System.out.println("Rollover executed successfully: " + response.acknowledged());
                System.out.println("New index created: " + response.newIndex());
            }
        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new RuntimeException("Failed to execute rollover", e);
        }
    }
}
```

### 冷热数据分离架构
```java
@Configuration
public class ElasticsearchClusterConfig {

    @Bean
    public RestHighLevelClient elasticsearchClient() {
        // 热节点配置 (SSD存储，高性能)
        HttpHost hotNode1 = new HttpHost("hot-node-1.example.com", 9200, "http");
        HttpHost hotNode2 = new HttpHost("hot-node-2.example.com", 9200, "http");

        // 温节点配置 (HDD存储，大容量)
        HttpHost warmNode1 = new HttpHost("warm-node-1.example.com", 9200, "http");
        HttpHost warmNode2 = new HttpHost("warm-node-2.example.com", 9200, "http");

        // 所有节点
        HttpHost[] allNodes = {hotNode1, hotNode2, warmNode1, warmNode2};

        RestClientBuilder builder = RestClient.builder(allNodes);

        // 配置连接超时和socket超时
        builder.setRequestConfigCallback(requestConfigBuilder -> {
            return requestConfigBuilder
                .setConnectTimeout(5000)
                .setSocketTimeout(60000);
        });

        // 配置重试策略
        builder.setHttpClientConfigCallback(httpClientBuilder -> {
            return httpClientBuilder
                .addInterceptorLast((HttpRequest request, HttpContext context) -> {
                    // 基于请求类型路由到不同节点池
                    if (request.getRequestUri().contains("/_search") ||
                        request.getRequestUri().contains("/_msearch")) {
                        // 读请求路由到热节点
                        request.setHeader("X-Elasticsearch-Node-Pool", "hot");
                    } else if (request.getRequestUri().contains("/_bulk") ||
                               request.getRequestUri().contains("/_index")) {
                        // 写请求路由到温节点
                        request.setHeader("X-Elasticsearch-Node-Pool", "warm");
                    }
                })
                .setRetryStrategy(new DefaultHttpRequestRetryStrategy(3, 1000));
        });

        return new RestHighLevelClient(builder);
    }

    @Bean
    public ElasticsearchRestTemplate elasticsearchRestTemplate(RestHighLevelClient client) {
        return new ElasticsearchRestTemplate(client);
    }
}
```

### 性能监控与指标收集
```java
@Component
public class ElasticsearchMetricsCollector {

    @Autowired
    private ElasticsearchRestTemplate elasticsearchRestTemplate;

    @Scheduled(fixedRate = 30000) // 每30秒收集一次
    public void collectMetrics() {
        try {
            // 获取集群健康状态
            ClusterHealthResponse health = elasticsearchRestTemplate.execute(client -> {
                return client.cluster().health(
                    new ClusterHealthRequest.Builder().build()
                ).get();
            });

            // 获取节点统计信息
            NodesStatsResponse stats = elasticsearchRestTemplate.execute(client -> {
                return client.nodes().stats(
                    new NodesStatsRequest.Builder().build()
                ).get();
            });

            // 记录指标
            System.out.println("Cluster status: " + health.status());
            System.out.println("Active shards: " + health.activeShards());
            System.out.println("Unassigned shards: " + health.unassignedShards());

            // 可以集成到Prometheus或日志系统
            // Metrics.counter("elasticsearch.cluster_status", "status", health.status().name()).increment();

        } catch (IOException | InterruptedException e) {
            Thread.currentThread().interrupt();
            System.err.println("Failed to collect Elasticsearch metrics: " + e.getMessage());
        }
    }
}
```

## Level 3: ES架构原理

```mermaid
graph TD
    A[SpringBoot应用] --> B[RestHighLevelClient]
    B --> C[协调节点 Coordinator Node]
    C --> D[数据节点1 Data Node]
    C --> E[数据节点2 Data Node]
    C --> F[数据节点3 Data Node]
    D --> G[主分片 Primary Shard]
    E --> H[副本分片 Replica Shard]
    F --> I[副本分片 Replica Shard]

    J[热节点 Hot Node] --> K[SSD存储]
    J --> L[高CPU配置]
    J --> M[大内存]

    N[温节点 Warm Node] --> O[HDD存储]
    N --> P[标准CPU配置]
    N --> Q[中等内存]

    style J fill:#ff9999,stroke:#333,stroke-width:2px
    style N fill:#99ccff,stroke:#333,stroke-width:2px
    style C fill:#99ff99,stroke:#333
    style D,E,F fill:#ffcc99,stroke:#333
```

### 核心架构组件详解

#### 1. 节点类型
- **协调节点 (Coordinator Node)**:
  - 不存储数据，只处理客户端请求
  - 负责请求路由、结果聚合
  - 轻量级，可以水平扩展
  - **SpringBoot集成**: 通过RestHighLevelClient自动路由

- **数据节点 (Data Node)**:
  - 存储实际数据和索引
  - 执行CRUD操作、搜索查询
  - 需要大存储和内存
  - **分片策略**: 每个索引分成多个分片，分布到不同节点

- **热节点 (Hot Node)**:
  - 存储最近、最常访问的数据
  - 配置：SSD存储、高CPU、大内存
  - 适用于：实时搜索、高频写入
  - **SpringBoot配置**: 通过节点池路由策略

- **温节点 (Warm Node)**:
  - 存储历史、不常访问的数据
  - 配置：HDD存储、标准CPU、中等内存
  - 适用于：归档数据、分析查询
  - **成本优化**: 存储成本降低50-70%

#### 2. 数据分布策略
```mermaid
graph LR
    A[索引 products] --> B[分片0]
    A --> C[分片1]
    A --> D[分片2]

    B --> E[主分片 @ Hot Node]
    B --> F[副本分片 @ Warm Node]

    C --> G[主分片 @ Hot Node]
    C --> H[副本分片 @ Warm Node]

    D --> I[主分片 @ Hot Node]
    D --> J[副本分片 @ Warm Node]
```

**分片分配规则**:
- 主分片优先分配到热节点
- 副本分片分配到温节点
- 新数据写入热节点
- 老数据自动迁移到温节点

#### 3. 查询执行流程
1. **客户端请求**: SpringBoot应用发送查询请求
2. **协调节点接收**: 任意协调节点接收请求
3. **分片定位**: 确定需要查询哪些分片
4. **分发查询**: 将查询分发到相关分片
5. **本地执行**: 每个分片在本地执行查询
6. **结果聚合**: 协调节点聚合所有分片结果
7. **返回响应**: 返回最终结果给客户端

#### 4. 索引优化策略
- **倒排索引**: 文本搜索的核心
- **列存优化**: 数值类型使用列存格式
- **缓存机制**: 查询缓存、请求缓存、分片请求缓存
- **预热策略**: 热点数据预热到内存

## Level 4: 底层理论

### 倒排索引原理
倒排索引是搜索引擎的核心数据结构，与传统数据库的正排索引相反。

**正排索引 (Forward Index)**:
```
文档ID -> 文档内容
1 -> "Java is great for enterprise applications"
2 -> "Python is great for data science"
3 -> "Java and Python are both popular languages"
```

**倒排索引 (Inverted Index)**:
```
term -> [文档ID, 位置, 频率]
Java -> [(1, 0, 1), (3, 0, 1)]
Python -> [(2, 0, 1), (3, 2, 1)]
great -> [(1, 2, 1), (2, 2, 1)]
for -> [(1, 3, 1), (2, 3, 1)]
enterprise -> [(1, 5, 1)]
data -> [(2, 5, 1)]
science -> [(2, 6, 1)]
both -> [(3, 4, 1)]
popular -> [(3, 5, 1)]
languages -> [(3, 6, 1)]
```

**倒排索引的优势**:
- **快速查找**: O(1)时间复杂度查找term
- **高效过滤**: 快速计算文档相关性
- **压缩存储**: 使用差值编码、位图等技术
- **并发友好**: 读多写少，适合搜索引擎场景

### LSM-Tree vs B+Tree

#### LSM-Tree (Log-Structured Merge-Tree)
Elasticsearch使用LSM-Tree作为底层存储引擎，特别适合写密集型场景。

**LSM-Tree架构**:
```mermaid
graph TD
    A[写入操作] --> B[内存表 MemTable]
    B --> C[不可变MemTable]
    C --> D[Minor Compaction]
    D --> E[SSTable Level 0]
    E --> F[Major Compaction]
    F --> G[SSTable Level 1]
    G --> H[SSTable Level N]
```

**LSM-Tree特点**:
- **写入优化**: 顺序写入磁盘，写入吞吐量高
- **读取代价**: 需要合并多个SSTable，读取性能较差
- **空间放大**: Compaction过程中需要额外空间
- **写入放大**: 每次Compaction都需要重写数据
- **时间复杂度**:
  - 写入: O(1) - 仅写入内存
  - 读取: O(log N) - 需要搜索多层SSTable

**适用场景**:
- 日志型数据
- 高写入吞吐量
- 读取频率相对较低

#### B+Tree
传统关系数据库使用B+Tree，适合随机读写场景。

**B+Tree特点**:
- **读取优化**: 平衡树结构，读取性能稳定
- **写入代价**: 需要寻找正确位置，可能引起页分裂
- **空间效率**: 存储效率高，无额外空间开销
- **时间复杂度**:
  - 读取: O(log N) - 平衡树搜索
  - 写入: O(log N) - 需要寻找位置和可能的重平衡

**适用场景**:
- 事务型数据
- 读写均衡
- 需要ACID保证

### 分布式一致性

#### Raft算法
Elasticsearch使用Raft算法的变体来保证集群一致性。

**Raft核心概念**:
- **Leader选举**: 通过心跳机制选举Leader
- **日志复制**: Leader将日志复制到Follower
- **提交规则**: 大多数节点确认后提交
- **脑裂防护**: 通过法定人数(quorum)机制

**选举流程**:
1. Follower超时未收到心跳，转为Candidate
2. Candidate向其他节点请求投票
3. 获得大多数投票的Candidate成为Leader
4. Leader定期发送心跳维持统治

**ES中的实现**:
- **Master节点**: 负责集群状态管理
- **Data节点**: 负责数据存储和查询
- **协调节点**: 负责请求路由和结果聚合
- **法定人数**: (number_of_master_nodes / 2) + 1

#### CAP理论在ES中的应用
Elasticsearch在CAP理论中偏向CP（一致性、分区容错性），但在配置上可以调整。

**ES的CAP权衡**:
- **C (Consistency)**:
  - 强一致性：写入需要等待所有副本确认
  - 最终一致性：写入主分片后立即返回
- **A (Availability)**:
  - 高可用：副本分片提供故障转移
  - 降级策略：主分片不可用时使用副本
- **P (Partition Tolerance)**:
  - 网络分区时，优先保证一致性
  - 通过法定人数机制防止脑裂

**配置选项**:
```yaml
# 一致性优先
action.write_consistency: quorum
# 可用性优先
action.write_consistency: one
# 超时设置
action.write_timeout: 30s
```

### 向量检索的数学基础
现代ES支持向量检索，基于以下数学原理：

#### 余弦相似度
```math
cos(θ) = \frac{A · B}{||A|| × ||B||} = \frac{\sum_{i=1}^{n} A_i B_i}{\sqrt{\sum_{i=1}^{n} A_i^2} × \sqrt{\sum_{i=1}^{n} B_i^2}}
```

**应用场景**:
- 语义搜索
- 相似度匹配
- 推荐系统

#### HNSW (Hierarchical Navigable Small World)
ES使用的高效向量索引算法。

**HNSW特点**:
- **多层图结构**: 快速导航
- **小世界属性**: 每个节点连接少量近邻
- **层次化**: 顶层稀疏，底层稠密
- **查询效率**: O(log N)时间复杂度

### 学习资源推荐

#### 基础理论
- **《数据库系统概念》** - Silberschatz, Korth, Sudarshan
- **《算法导论》** - Cormen, Leiserson, Rivest, Stein
- **《分布式系统：概念与设计》** - Coulouris, Dollimore, Kindberg

#### ES深入
- **《Elasticsearch: The Definitive Guide》** - Clinton Gormley, Zachary Tong
- **《Mastering Elasticsearch》** - Bharvi Dixit
- **Elastic官方文档**: https://www.elastic.co/guide/

#### 实践建议
1. **从Level 1开始**: 先掌握SpringBoot集成
2. **逐步深入**: 每个级别至少实践1-2周
3. **项目驱动**: 结合实际项目应用所学知识
4. **性能测试**: 学习JMeter/Locust进行压力测试
5. **监控体系**: 集成Prometheus+Grafana监控ES集群

#### 下一步学习建议
- **Level 1完成**: 尝试在项目中集成ES实现搜索功能
- **Level 2准备**: 学习ES集群部署和监控
- **Level 3准备**: 阅读ES源码，理解核心架构
- **Level 4准备**: 学习分布式系统理论和算法