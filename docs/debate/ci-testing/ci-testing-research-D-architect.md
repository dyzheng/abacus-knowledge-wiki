# 角色D: 可扩展架构师 — R1 调研笔记

## 搜索关键词
- test framework extensibility patterns software architecture

## 调研发现

### 信息源1: Substack - Extensibility Design
- **关键发现**: "Extensibility is all about creating a system that can easily accommodate new features or modifications without requiring major rewrites"
- **关键发现**: "Implement extension points in your architecture... modular design, Open/Closed Principle, plugin architectures, API-first approach"
- **观点**: 可扩展性需要提前设计，而非事后补丁
- **启示**: 五层架构需要考虑新增测试类型时的扩展成本

### 信息源2: Xaibo - Modular AI Agent Framework
- **关键发现**: "Extensibility... is one of the most critical characteristics of any framework intended for long-term use"
- **关键发现**: "Protocol-driven architecture... Open Extension, Substitutional Extension, Additive Extension"
- **观点**: 协议驱动的架构让扩展不需要修改现有代码
- **启示**: 五层应该定义清晰的协议/接口，让新增测试类型只需实现协议

### 信息源3: JUnit5 Architecture
- **关键发现**: "modularity and the inclusion of callbacks to allow extensibility from many points in the test lifecycle"
- **观点**: JUnit5 通过生命周期回调实现扩展点
- **启示**: 每层测试可以定义生命周期钩子（before_test, after_test, on_fail）

### 信息源4: Observer Design Pattern
- **关键发现**: "Framework Extensibility through Observer Design Pattern"
- **观点**: 观察者模式让扩展可以监听测试事件
- **启示**: L5 知识质量测试可以作为观察者监听 L4 结果

### 信息源5: Plugin Architecture
- **关键发现**: "Domain-Specific Extensions: Specialized implementations can be created for specific domains"
- **观点**: 插件架构支持领域特定扩展
- **启示**: ABACUS Wiki 可以有特定扩展（如参数定义一致性测试）

## 调研结论
- **核心发现**: 可扩展性取决于"新增测试类型的成本"
- **对五层的判断**: 五层如果定义清晰的协议，新增测试只需实现协议，成本可控；但如果五层耦合，新增测试需要修改多个层，成本很高
- **关键问题**: Drift 和 Traceability 两层是否可独立扩展？新增知识领域时，需要修改哪些层？
- **倾向**: 支持五层，但需要明确每层的协议/接口定义