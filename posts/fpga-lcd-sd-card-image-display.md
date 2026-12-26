FPGA实现LCD显示SD卡内的图片：（基于GOWIN）

要想实现FPGA驱动LCD显示SD卡的图片 我们首先需要了解LCD常见的接口协议：例如SPI IIC RGB等等 由于当前本项目使用的是RGB协议 那就讲解一下这个RGB协议

RGB具有以下特性：

- 24位RGB并行接口
- 同步时序驱动
- 支持高分辨率（1024×768以上）
- 支持高刷新率（60Hz以上）
- 实时显示，无缓存

<img src="../assets/posts/fpga-lcd-sd-card-image-display/rgb-interface.png" alt="image-20260904010229616" style="zoom: 67%;" />

RGB时序参数
<img src="../assets/posts/fpga-lcd-sd-card-image-display/rgb-timing-parameters-a.png" alt="image-20260904010433641" style="zoom:50%;" /><img src="../assets/posts/fpga-lcd-sd-card-image-display/rgb-timing-parameters-b.png" alt="image-20260904010455980" style="zoom:50%;" />

典型的RGB时序参数
<img src="../assets/posts/fpga-lcd-sd-card-image-display/rgb-timing-example.png" alt="image-20260904010615041" style="zoom:67%;" />

在此有些人可能对行，场以及前沿后沿不是很了解
简单来说 行就是第几行 场就是第几帧

前沿（Front Porch）和后沿（Back Porch）属于**消隐区（Blanking Interval）\**的一部分，它们的主要作用是\**给硬件（显示驱动芯片、电子枪或数据传输接口）留出足够的反应与同步缓冲时间**，防止图像出现拉丝、错位或边缘缺失。

这一概念最早源于阴极射线管（CRT）大头显示器时代，但在现在的 LCD/OLED 显示屏中依然被强制保留。

### 关键概念与作用分析

- **前沿（Front Porch）**：

  - **含义**：一帧（或一行）图像**有效数据发送完毕后**，到下一个**同步信号（Sync）触发之前**的这段等待时间。
  - **作用**：确保上一行的像素数据已经完全传输完毕并被屏端锁定，避免数据传输卡在半路时突发同步脉冲导致图像边缘花屏。

- **后沿（Back Porch）**：

  - **含义**：**同步信号结束之后**，到下一个**有效数据开始发送之前**的这段等待时间。
  - **作用**：给屏幕驱动芯片内部的时钟恢复电路（PLL）、偏置电压稳定电路以及行/列地址解码器留出充足的建立时间。只有等信号彻底稳定后，再拉高 `DE` 开始发数据，才能保证左侧/上侧的第一个像素点位置精准无偏。

  ### 消隐区的四个组成部分（以行扫描为例）

  一行完整的 RGB 扫描时间（`H_TOTAL`）在时序上分为 4 个阶段：

| **阶段名称**             | **Verilog 代码中的条件判断**                      | **信号状态**        | **硬件在做什么**                      |
| ------------------------ | ------------------------------------------------- | ------------------- | ------------------------------------- |
| **行同步区 (Sync)**      | `h_cnt < H_SYNC_WIDTH`                            | `HSYNC = 0`         | 发出复位/换行命令                     |
| **行后沿 (Back Porch)**  | `H_SYNC_WIDTH <= h_cnt < (Sync + Back)`           | `HSYNC = 1, DE = 0` | 驱动芯片准备准备，稳定电压与时钟      |
| **有效显示区 (Active)**  | `(Sync + Back) <= h_cnt < (Sync + Back + Active)` | **`DE = 1`**        | **屏幕点亮，逐个像素刷出颜色**        |
| **行前沿 (Front Porch)** | `(Sync + Back + Active) <= h_cnt < H_TOTAL`       | `DE = 0`            | 数据发完了，收尾缓冲，准备下一次 Sync |

### 如果没有或配错了前沿/后沿会怎样？

- **参数过小（缓冲不够）**：屏幕边缘的数据来不及稳定就被采样，导致图像**左边或右边缺失一两列像素**，或者图像边缘出现撕裂、水波纹。
- **参数过大（浪费时序）**：在总像素时钟（`pclk`）不变的情况下，无意义地占用了有效刷新时间，可能导致屏幕实际帧率（FPS）下降。

**FPGA RGB时序生成示例：**

```verilog
// RGB时序生成器：基于像素时钟 (pclk) 产生标准 RGB 屏幕所需的行/场同步信号及数据使能信号
always @(posedge pclk) begin
    if (!rst_n) begin
        // 异步/同步复位：清零计数器，初始化控制信号为低电平
        h_cnt <= 16'h0;
        v_cnt <= 16'h0;
        hsync <= 1'b0;
        vsync <= 1'b0;
        de    <= 1'b0;
    end else begin
        // =========================================================================
        // 1. 行/场像素计数器逻辑 (Horizontal & Vertical Counters)
        // =========================================================================
        
        // 行计数器：每个 pclk 时钟周期自增 1，扫描当前行的像素点
        if (h_cnt == H_TOTAL - 1) begin
            h_cnt <= 16'h0; // 当前行扫描完毕（到达包含消隐区在内的总宽度），行计数器归零
            
            // 场计数器：只有在一行完全扫描结束时，场计数器才自增 1（切换到下一行）
            if (v_cnt == V_TOTAL - 1) begin
                v_cnt <= 16'h0; // 一帧图像的所有行扫描完毕，场计数器归零，准备开始新一帧
            end else begin
                v_cnt <= v_cnt + 1'b1; // 逐行累加
            end
        end else begin
            h_cnt <= h_cnt + 1'b1; // 行内像素点逐个累加
        end
        
        // =========================================================================
        // 2. 行同步信号生成 (Horizontal Sync Signal - HSYNC)
        // =========================================================================
        // 默认为低电平有效（取决于屏参数）：在行扫描的前 H_SYNC_WIDTH 个周期内拉低
        if (h_cnt < H_SYNC_WIDTH) begin
            hsync <= 1'b0; // 行同步脉冲激活，通知屏端触发换行
        end else begin
            hsync <= 1'b1; // 释放行同步信号
        end
        
        // =========================================================================
        // 3. 场同步信号生成 (Vertical Sync Signal - VSYNC)
        // =========================================================================
        // 默认为低电平有效：在一帧扫描的前 V_SYNC_WIDTH 行内拉低
        if (v_cnt < V_SYNC_WIDTH) begin
            vsync <= 1'b0; // 场同步脉冲激活，通知屏端触发换帧（回到左上角）
        end else begin
            vsync <= 1'b1; // 释放场同步信号
        end
        
        // =========================================================================
        // 4. 数据使能信号生成 (Data Enable - DE)
        // =========================================================================
        // 只有当行计数和场计数同时避开同步区（Sync）和后沿区（Back Porch），
        // 落在真正的有效像素显示区域（Active Area）内时，DE 才拉高
        if ((h_cnt >= H_SYNC_WIDTH + H_BACK_PORCH) &&                        // 行逻辑：避开行同步和行后沿
            (h_cnt <  H_SYNC_WIDTH + H_BACK_PORCH + H_ACTIVE) &&            // 行逻辑：处于行有效数据区
            (v_cnt >= V_SYNC_WIDTH + V_BACK_PORCH) &&                        // 场逻辑：避开场同步和场后沿
            (v_cnt <  V_SYNC_WIDTH + V_BACK_PORCH + V_ACTIVE)) begin         // 场逻辑：处于场有效数据区
            de <= 1'b1; // 数据有效，此时数据总线上传输的 RGB 颜色会被屏幕渲染
        end else begin
            de <= 1'b0; // 消隐期（前沿/后沿/同步区），屏蔽颜色数据
        end
    end
end
```

接下来讲解一下时序参数要如何计算：
1.像素时钟频率计算：

<img src="../assets/posts/fpga-lcd-sd-card-image-display/pixel-clock-formula.png" alt="image-20260904012755918" style="zoom: 67%;" />

2.示例：

<img src="../assets/posts/fpga-lcd-sd-card-image-display/pixel-clock-example.png" alt="image-20260904012848430" style="zoom: 67%;" />

这里算出的 **27.7MHz** 和实际工业标准的 **33.26MHz（通常习惯称 33.3MHz）** 差了不少，主要是因为“选取的消隐区参数不同”**以及**“遵循的标准规范（如 VESA CVT 标准）不同”。

具体原因可以从以下三点来理解：

### 1. 示例中取的消隐参数太“紧凑”（消隐时间偏小）

图中的计算使用的是某一特定液晶屏的**极限/最小消隐参数**：

- `H_TOTAL = 800 + 23 + 46 + 16 = 885`
- `V_TOTAL = 480 + 10 + 23 + 10 = 523`

但业内最通用的 **VESA 工业标准时序（VESA CVT/DMT 标准）** 给 800×480@60Hz 留出的消隐余量更大（通常 `H_TOTAL` 在 **1056** 左右，`V_TOTAL` 在 **525** 左右）：

$$PCLK_{\text{标准}} = 1056 \times 525 \times 60 \text{ Hz} \approx 33,264,000 \text{ Hz} \approx \mathbf{33.26\text{ MHz}}$$

消隐区留得更大，是为了适应市面上绝大多数不同品牌、不同质量的显示芯片和传输线缆，保证兼容性。

### 2. 硬件晶振分频与 PLL 的现实限制

在实际硬件（如 STM32 LTDC、FPGA 或显卡）中，像素时钟是通过系统的 PLL（锁相环）分频出来的。

- 如果为了刚好凑出 27.7MHz，PLL 的分频系数可能极其繁琐，甚至产生很大的时钟抖动（Jitter）。
- **33.3MHz**（即 100MHz 三分频，或 300MHz 9分频）在数字电路中**极易由标准晶振精准分频得到**，因此工程上行业统一选用了 33.26MHz ~ 33.3MHz 这个更容易生成的频率。

### 3. 实际工程中怎么选？

- **以屏幕手册（Datasheet）为准**：这只是计算示例。每块 RGB 屏的 Specification 里都会明确给出一个 **Typ（典型值）** 的 PCLK 频率。

- **时序与频率绑定**：

  - 如果你把代码里的消隐参数配成了 `885 × 523`，你就**必须**把 PCLK 设为 **27.7MHz**。

  - 如果你直接给屏幕喂了 **33.26MHz** 的时钟，但参数依然用 `885 × 523`，屏幕的实际刷新率就会飙升到：

    $$\text{FPS} = \frac{33,260,000}{885 \times 523} \approx \mathbf{71.8\text{ Hz}}$$

    这超出了 60Hz 的设计初衷，部分屏幕可能会因此出现花屏或无法显示。

3.刷新率计算：

<img src="../assets/posts/fpga-lcd-sd-card-image-display/refresh-rate-formula.png" alt="image-20260904013033252" style="zoom:67%;" />

在电路设计和 FPGA/MCU 驱动开发中，**计算刷新率的核心作用是验证时序配置是否合规，防止硬件烧屏、花屏或无法显示**。

在实际写代码或画电路板时，这个公式主要用来解决以下工程问题：

### 1. 检查是否超过屏幕的硬件极限

每款液晶屏（TFT-LCD）的数据手册（Datasheet）中都会明确标注刷新率范围（通常为 **50Hz ~ 70Hz**，典型值 **60Hz**）。

- **算出来太高（如 > 75Hz）**：屏端驱动 IC 来不及响应，会导致**画质抖动、水波纹、偏色，甚至触发硬件保护直接黑屏**。
- **算出来太低（如 < 45Hz）**：画面会出现肉眼可见的闪烁（Flicker），长期观察极易导致视觉疲劳。

### 2. 反向指导 PCLK 锁存时钟或消隐参数的调整

这个公式其实是一个平衡三者关系的杠杆：

$$\text{刷新率} = \frac{\text{PCLK}}{H\_TOTAL \times V\_TOTAL}$$

在实际开发中，你往往需要根据计算结果进行“反向凑数”：

- **情况 A（PCLK 固定）**：比如你的 FPGA/MCU 硬件锁相环（PLL）只能精准分频出 `33.26MHz`。如果直接套用紧凑参数算出来是 **71.8Hz**（如你的截图所示，已超标），你就必须**主动加大行/场消隐区（H_TOTAL / V_TOTAL）**，把帧率拉回到安全的 **60Hz**。

- **情况 B（消隐参数固定）**：如果你限定了消隐参数为 `885 × 523`，为了达到标准的 **60Hz** 刷新率，你就需要重新计算并降低 PCLK：

  $$\text{PCLK} = 885 \times 523 \times 60 \approx \mathbf{27.7\text{MHz}}$$

### 3. 为动画渲染与帧率同步（V-Sync）提供时间基准

知道精确的刷新率，才能算出一帧图像的**物理耗时**：

$$\text{一帧耗时} = \frac{1}{\text{刷新率}} = \frac{1}{71.8\text{Hz}} \approx \mathbf{13.92\text{ms}}$$

在编写图形库（如 LVGL）或渲染动画时，开发人员需要知道每隔多少毫秒（如 $13.92\text{ms}$）才会触发一次 `VSYNC` 中断，以此来精准控制帧缓冲（Frame Buffer）的切换时机，避免画面产生撕裂（Tearing）。

接下来我们来了解一下SD卡

2.1.1 SD卡的分类与特点
SD卡（Secure Digital Card）是一种基于半导体快闪记忆器的新一代记忆设备。它广泛应用于便携式设备中，如数码相机、智能手机、平板电脑和嵌入式系统等。SD卡的主要特点包括高速数据传输、小尺寸设计、良好的兼容性及优越的数据安全性。

SD卡的分类主要按照其容量大小和速度等级，包括SDSC（标准容量）、SDHC（高容量）和SDXC（扩展容量）等类型。每种类型的SD卡都有其独特的优势，例如SDXC类型支持高达2TB的存储容量和更高的传输速度。

2.1.2 SD卡的电气特性与接口
SD卡的电气特性包括供电电压、总线类型和数据传输速率。SD卡标准支持3.3V和1.8V的供电电压。总线类型根据SD卡版本的不同而有所差异，主要有SD模式、SPI模式和SDIO模式。在FPGA中，通常使用SPI模式进行读写操作，因为它的协议相对简单，对FPGA资源要求较低。

SD卡的接口是用于与外部设备通信的物理连接点。典型的SD卡接口包括数据线、命令线和电源线。数据线负责传输用户数据，命令线用于发送命令和接收响应，电源线提供必需的电能。

2.2 SD卡在FPGA中的读写流程
2.2.1 读写操作的初始化过程
初始化是SD卡读写操作的第一步，需要确保FPGA与SD卡正确地建立了通信连接。初始化过程主要包括上电、时钟频率设定、通信模式选择、复位以及识别SD卡。

通常，初始化过程遵循SD卡协议的步骤：

上电复位SD卡，确保卡片处于待命状态。
根据SD卡支持的时钟频率设置FPGA的时钟输出。
选择适当的通信模式（例如SPI模式）并发送复位命令。
发送初始化命令序列，等待SD卡响应以确认其工作状态。
进行卡识别过程，获取SD卡的容量、速度等级等参数信息。
SD卡的读取接口一般为SPI和SDIO接口 SPI较为常见 现在来介绍一下这个SDIO接口
SDIO接口的特点与优势
SDIO（Secure Digital Input/Output）接口是一种多功能接口，可同时支持数据通信和I/O操作。与传统的SPI接口相比，SDIO提供了更高的带宽和更丰富的功能。SDIO接口支持以下特点：

高速数据传输：支持高达50MHz的时钟频率，比SPI更高。
多功能支持：除了数据传输外，还支持如蓝牙、Wi-Fi等无线模块。
即插即用：设备连接和断开时无需重启系统。
节省I/O引脚：单个SDIO设备最多可使用6个从属接口，且每个接口可以共享数据和命令线。

在FPGA中应用SDIO接口，需要根据SDIO协议的技术规范来设计相应的硬件逻辑。SDIO通信的实现涉及到更为复杂的协议处理和设备管理。以下为一些关键点：

- 配置SDIO设备的速率和协议参数。
- 处理设备插入和移除事件。
- 实现数据和命令的多路复用传输。

SDIO接口实现较为复杂 下面引入本工程的代码 以便讲解和分析

1.sdcmd_ctrl 最底层 SD 总线控制：

- 产生 `sdclk`；
- 驱动/释放双向 `sdcmd`；
- 发送 48-bit SD 命令；
- 接收命令响应；
- 处理 CRC、超时和 `busy/done`

```verilog
//--------------------------------------------------------------------------------------------------------
// 模块名称 : sdcmd_ctrl
// 模块类型 : 可综合逻辑, 属于 SD卡读写 IP 的子模块
// 语言标准 : Verilog 2001 (IEEE1364-2001)
// 核心功能 : SD 卡 CMD 命令总线的收发控制器（负责产生时钟、发送命令、计算CRC7、接收并解析响应）
// 实例化于 : sd_reader (SD 卡读取顶层模块)
//--------------------------------------------------------------------------------------------------------

module sdcmd_ctrl (
    input  wire        rstn,        // 低电平有效的异步复位信号
    input  wire        clk,         // 系统主时钟输入

    // SD卡物理接口信号 (sdclk 和 sdcmd)
    output reg         sdclk,       // 输出给 SD 卡的驱动时钟 (由系统时钟分频得到)
    inout              sdcmd,       // SD 卡命令/响应双向总线 (三态门)

    // 配置参数
    input  wire [15:0] clkdiv,      // 时钟分频系数，用于控制 sdclk 的频率

    // 用户控制输入信号 (控制端发起命令请求)
    input  wire        start,       // 命令发送启动脉冲 (高电平有效)
    input  wire [15:0] precnt,      // 发送命令前的预等待/延迟时钟周期数
    input  wire [ 5:0] cmd,         // 待发送的 SD 命令索引 (例如 6'd17 表示 CMD17)
    input  wire [31:0] arg,         // 待发送命令的 32 位参数 (例如扇区 LBA 地址)

    // 用户状态输出信号
    output reg         busy,        // 忙状态标志: 1-当前正在执行命令传输流程; 0-空闲
    output reg         done,        // 完成脉冲: 命令发送且响应接收完成后拉高 1 个周期
    output reg         timeout,     // 超时错误标志: 等待 SD 卡响应超时时拉高
    output reg         syntaxe,     // 语法/格式错误标志: 接收到的响应帧起始位或命令号匹配失败
    output wire [31:0] resparg      // 提取到的 32 位 SD 卡响应参数 (Response Argument)
);

// 仿真初始状态设置 (仅仿真有效，综合时由 rstn 决定初始值)
initial {busy, done, timeout, syntaxe} = 4'b0000;
initial sdclk = 1'b0;

// 常量定义：SD 卡响应超时计数值 (最大等待 250 个 SDCLK 周期)
localparam [7:0] TIMEOUT = 8'd250;

// 三态总线控制信号
reg sdcmdoe  = 1 me'b0;               // 三态门使能: 1-驱动输出, 0-高阻输入
reg sdcmdout = 1'b1;               // 输出到 sdcmd 上的串行数据 (默认保持高电平空闲)

// sdcmd 双向三态总线驱动控制逻辑
assign sdcmd = sdcmdoe ? sdcmdout : 1'bz; // 使能拉高时输出，否则切为高阻态
wire sdcmdin = sdcmdoe ? 1'b1 : sdcmd;   // 处于输出状态时内部读回 1，高阻输入状态时读取物理总线电平

//--------------------------------------------------------------------------------------------------------
// 函数 : CalcCrc7
// 功能 : 逐位迭代计算 SD 卡命令帧需要的 CRC7 校验码
// 逻辑 : 多项式为 G(x) = x^7 + x^3 + 1 (标准 SD CRC7 算法)
//--------------------------------------------------------------------------------------------------------
function [6:0] CalcCrc7;
    input [6:0] crc;
    input       inbit;
    begin
        CalcCrc7 = {crc[5:0], crc[6]^inbit} ^ {3'b0, crc[6]^inbit, 3'b0};
    end
endfunction

// 命令发送帧拼接相关寄存器
reg  [ 5:0] req_cmd = 6'b0;         // 锁存用户输入的 6 位命令索引 [45:40]
reg  [31:0] req_arg = 32'b0;        // 锁存用户输入的 32 位命令参数 [39:8]
reg  [ 6:0] req_crc = 7'b0;         // 用于实时计算并存储的 7 位 CRC7 [7:1]

// 拼接完整的 52 位 SD 命令请求帧：
// [51:50]=2'b11(传输方向:主机到卡), [49:44]=命令号, [43:12]=32位参数, [11:5]=CRC7, [4]=1'b1(结束位)
// 注意：此处 6'b111101 高两位 11 为前导/方向位，后面 1101 即为传输起始标记
wire [51:0] request = {6'b111101, req_cmd, req_arg, req_crc, 1'b1};

// 响应接收移位寄存器 (接收 SD 卡返回的 39 位数据)
reg [38:0] response = 39'b0;

// 截取响应帧中的 32 位有效参数部分输出给外部
assign resparg = response[31:0];

// 分频器与计数器定义
reg  [17:0] clkdivr = 18'h3ffff;   // 动态锁存的时钟分频周期比较值
reg  [17:0] clkcnt  = 18'b0;       // 分频主计数器
reg  [15:0] cnt1 = 16'b0;          // 计数器1: 预等待周期计数 (precnt)
reg  [ 5:0] cnt2 = 6'h3f;          // 计数器2: 命令发送移位计数 (最大51位)
reg  [ 7:0] cnt3 = 8'b0;           // 计数器3: 等待 SD 卡响应超时计数器
reg  [ 7:0] cnt4 = 8'hff;          // 计数器4: 响应接收移位计数器

//--------------------------------------------------------------------------------------------------------
// 主时序逻辑逻辑控制块
//--------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn)
    if(~rstn) begin
        // 复位状态：复位所有寄存器与控制标志
        {busy, done, timeout, syntaxe} <= 4'b0000;
        sdclk <= 1'b0;
        {sdcmdoe, sdcmdout} <= 2'b01;
        {req_cmd, req_arg, req_crc} <= 45'b0;
        response <= 39'b0;
        clkdivr <= 18'h3ffff;
        clkcnt  <= 18'b0;
        cnt1 <= 16'b0;
        cnt2 <= 6'h3f;
        cnt3 <= 8'b0;
        cnt4 <= 8 me'hff;
    end else begin
        // 默认将脉冲信号清零 (单周期脉冲)
        {done, timeout, syntaxe} <= 3'b000;
        
        // --- 1. 时钟分频生成模块 (产生 sdclk) ---
        clkcnt <= ( clkcnt < {clkdivr[16:0], 1'b1} ) ? clkcnt + 18'd1 : 18'b0;
        
        if (clkcnt == 18'b0)
            clkdivr <= {2'h0, clkdiv} + 18'd1; // 动态更新分频周期
        
        // 翻转产生翻转率 50% 的 sdclk 时钟信号
        if (clkcnt == clkdivr)
            sdclk <= 1'b0;                     // 下降沿：在此沿更新发送数据
        else if (clkcnt == {clkdivr[16:0], 1'b1})
            sdclk <= 1'b1;                     // 上升沿：在此沿采样响应数据
        
        // --- 2. 控制状态机逻辑 ---
        if (~busy) begin
            // 【空闲状态】: 监听 start 启动信号，锁存输入参数并初始化计数器
            if (start) busy <= 1'b1;
            req_cmd <= cmd;
            req_arg <= arg;
            req_crc <= 7'b0;
            cnt1 <= precnt;       // 加载预延迟周期数
            cnt2 <= 6'd51;        // 加载命令帧总位数 (51~0，共52位)
            cnt3 <= TIMEOUT;      // 加载超时计数值 (250)
            cnt4 <= 8'd134;       // 加载接收阶段控制参数
        end else if (done) begin
            // 【完成状态】: 命令交互完成，清除忙标志
            busy <= 1 me'b0;
        end else if (clkcnt == clkdivr) begin
            // 【数据发送阶段】: 在 sdclk 下降沿更新输出数据 (确保 SD 卡在上升沿能稳定采样)
            {sdcmdoe, sdcmdout} <= 2'b01; // 默认切回高阻，输出高电平
            
            if (cnt1 != 16'b0) begin
                // 阶段 A: 执行预等待延迟
                cnt1 <= cnt1 - 16'd1;
            end else if (cnt2 != 6'h3f) begin
                // 阶段 B: 串行移位发送 52 位命令帧
                cnt2 <= cnt2 - 6'd1;
                {sdcmdoe, sdcmdout} <= {1'b1, request[cnt2]}; // 打开使能，串行吐出 Bit
                
                // 动态更新 CRC7 校验码 (仅对 CMD索引 和 参数 部分做 CRC 计算)
                if (cnt2 >= 8 && cnt2 < 48) 
                    req_crc <= CalcCrc7(req_crc, request[cnt2]);
            end
        end else if (clkcnt == {clkdivr[16:0], 1'b1} && cnt1 == 16'b0 && cnt2 == 6'h3f) begin
            // 【数据接收阶段】: 在 sdclk 上升沿采样 SD 卡返回的数据
            if (cnt3 != 8'b0) begin
                // 阶段 C: 等待 SD 卡拉低总线以响应 (起始位为低电平 0)
                cnt3 <= cnt3 - 8'd1;
                if (~sdcmdin)
                    cnt3 <= 8'b0; // 检测到起始位 0，退出等待，进入接收逻辑
                else if (cnt3 == 8'd1)
                    // 超过 250 个周期未检测到起始位，判定为超时
                    {done, timeout, syntaxe} <= 3'b110;
            end else if (cnt4 != 8'hff) begin
                // 阶段 D: 串行移位接收 SD 卡返回的响应帧数据
                cnt4 <= cnt4 - 8'd1;
                
                // 移位锁存响应内容
                if (cnt4 >= 8'd96)
                    response <= {response[37:0], sdcmdin};
                    
                // 接收完成：检查响应格式并产生 done 结束脉冲
                if (cnt4 == 8'b0) begin
                    {done, timeout} <= 2'b10;
                    // 语法/校验检查：
                    // 1. response[38] 代表传输方向/起始标识，应为 0
                    // 2. 检查返回的命令号是否与发出的 req_cmd 匹配 (特殊命令 6'h3f 或 6'b0 豁免)
                    syntaxe <= response[38] || ((response[37:32] != req_cmd) && (response[37:32] != 6'h3f) && (response[37:32] != 6'b0));
                end
            end
        end
    end

endmodule
```

代码部分涉及到很多状态机的内容，有些复杂的问题可以咨询ai详细介绍一下代码

<pre class="module-diagram" aria-label="sdcmd_ctrl IP 模块结构图">
=========================================================================================

                                     sdcmd_ctrl IP 模块
=========================================================================================
</pre>
                                     +---------------+
                                     |  sdcmd_ctrl   |
                                     |               |
             [ 系统时钟与复位 ]       |               |        [ SD 物理总线接口 ]
    ---------------------------------+               +----------------------------------
    clk  --------------------------> |               | ====> sdclk (SD卡驱动时钟)
    rstn --------------------------> |               |
                                     |               | <===> sdcmd (CMD双向命令/响应总线)
             [ 时钟配置 ]            |               |       |
    ---------------------------------+               |       |-- (内部三态门驱动控制)
    clkdiv [15:0] -----------------> |               |           - 输出驱动模式
                                     |               |           - 高阻输入采样模式
             [ 用户控制输入 ]        |   内部核心    |
    ---------------------------------+   控制逻辑    |        [ 运行状态标志 ]
    start -------------------------> |               +----------------------------------
    precnt [15:0] -----------------> |               | ----> busy     (忙状态)
    cmd [5:0] ---------------------> |   +-------+   | ----> done     (完成脉冲)
    arg [31:0] --------------------> |   | CRC7  |   | ----> timeout  (响应超时错误)
                                     |   +-------+   | ----> syntaxe  (响应语法/格式错误)
                                     |               |
                                     |               |        [ 解析出的响应数据 Payload ]
                                     |               +----------------------------------
                                     |               | ====> resparg [31:0] (32位响应参数)
                                     +---------------+
=========================================================================================

2.sd_reader.svSD 卡协议控制层：



- 初始化 SD 卡；

- 识别 SDv1、SDv2、SDHC；

- 发送 `CMD0`、`CMD8`、`ACMD41`、`CMD17`；

- 接收 `DAT0` 上的 512 字节扇区数据；

- 输出 `rvalid/raddr/rdata`。

  

```verilog
// https://github.com/WangXuan95/FPGA-SDcard-Reader
//--------------------------------------------------------------------------------------------------------
// 模块名称 : sd_reader
// 模块类型 : 可综合，IP 顶层模块
// 语法标准 : Verilog 2001 (IEEE1364-2001)
// 功能描述 : SD 主控模块，用于初始化 SD 卡并读取指定扇区数据
// 兼容性   : 支持卡类型 SDv1.1, SDv2 或 SDHCv2
//--------------------------------------------------------------------------------------------------------

module sd_reader # (
    parameter [2:0] CLK_DIV = 3'd1,     // 时钟分频参数：
                                        // 当系统 clk =   0 ~  25MHz 时，设置 CLK_DIV = 3'd0
                                        // 当系统 clk =  25 ~  50MHz 时，设置 CLK_DIV = 3'd1
                                        // 当系统 clk =  50 ~ 100MHz 时，设置 CLK_DIV = 3'd2
                                        // 当系统 clk = 100 ~ 200MHz 时，设置 CLK_DIV = 3'd3
                                        // ......
    parameter       SIMULATE = 0        // 仿真模式开关：1=加快初始化与等待周期以缩短仿真时间；0=实际硬件部署
) (
    // 复位信号：低电平有效，1:正常工作，0:系统复位
    input  wire         rstn,
    // 系统主时钟
    input  wire         clk,
    // SD卡物理接口信号（直接连接至SD卡，本设计使用 1-bit SPI/SD 模式，无需 sddat1~sddat3）
    output wire         sdclk,          // SD 卡驱动时钟
    inout               sdcmd,          // SD 卡命令/响应双向总线
    input  wire         sddat0,         // SD 卡数据线 0（FPGA 仅读取该信号，绝不主动驱动）
    
    // SD 卡初始化与工作状态指示
    output wire [ 3:0]  card_stat,      // 显示当前 SD 卡初始化的状态机状态
    output reg  [ 1:0]  card_type,      // 卡类型识别：0=未知(UNKNOWN), 1=SDv1, 2=SDv2, 3=SDHCv2
    
    // 用户读扇区命令接口（与系统时钟 clk 同步）
    input  wire         rstart,         // 读扇区触发信号（脉冲或高电平）
    input  wire [31:0]  rsector,        // 目标读取的扇区号（LBA 地址）
    output wire         rbusy,          // 读忙信号：1 表示正在初始化或正在读取，0 表示空闲可接受新命令
    output wire         rdone,          // 读完成脉冲：读取完一个 512 字节扇区后产生高电平
    
    // 扇区数据输出接口（与系统时钟 clk 同步）
    output reg          outen,          // 数据输出使能：高电平时表示 outbyte 上的数据有效
    output reg  [ 8:0]  outaddr,        // 字节地址指针：范围 0 ~ 511（对应单扇区 512 字节）
    output reg  [ 7:0]  outbyte         // 当前读取出来的单个字节数据
);

// 寄存器初始值设定
initial {outen, outaddr, outbyte} = 0;

// SD 卡类型编码枚举
localparam [1:0] UNKNOWN = 2'd0,       // 未知类型 / 初始化未完成
                 SDv1    = 2'd1,       // 1.x 标准容量卡 (≤2GB)
                 SDv2    = 2'd2,       // 2.x 标准容量卡 (≤2GB, 按字节寻址)
                 SDHCv2  = 2'd3;       // 2.x/3.x 高容量卡 (>2GB, 按扇区寻址)

// 根据系统时钟计算高速与低速时钟的分频系数
localparam [15:0] FASTCLKDIV = 16'd1 << CLK_DIV ;
localparam [15:0] SLOWCLKDIV = FASTCLKDIV * (SIMULATE ? 16'd2 : 16'd48); // 初始化阶段需用 400kHz 左右低速时钟

// 内部控制寄存器
reg        start      = 1 me / 1'b0;    // 触发底层 sdcmd_ctrl 发送命令的使能信号
reg [15:0] precnt     = 0;          // 发送命令前的时钟延时等待计数
reg [ 5:0] cmd        = 0;          // 当前发送的 SD 命令号 (如 CMD0, CMD8 等)
reg [31:0] arg        = 0;          // 当前发送命令携带的 32-bit 参数
reg [15:0] clkdiv     = SLOWCLKDIV; // 给底层命令控制器的分频系数
reg [31:0] rsectoraddr = 0;         // 锁存的目标读取地址（字节地址或块地址）

// 底层命令控制器 sdcmd_ctrl 的状态反馈信号
wire        busy, done, timeout, syntaxe;
wire[31:0] resparg;                 // SD 卡返回 Response 中的 32 位参数

reg        sdv1_maybe = 1'b0;       // 怀疑是 SDv1 卡的标记位
reg [ 2:0] cmd8_cnt   = 0;          // CMD8 命令重试计数器
reg [15:0] rca        = 0;          // 锁定 SD 卡发布相对地址 (Relative Card Address)

// 主命令控制状态机（对应 SD 卡初始化及读取流程）
localparam [3:0] CMD0=4'd0, CMD8=4'd1, CMD55_41=4'd2, ACMD41=4'd3,
                 CMD2=4'd4, CMD3=4'd5, CMD7=4'd6, CMD16=4'd7,
                 CMD17=4'd8, READING=4'd9, READING2=4'd10;
reg [3:0] sdcmd_stat = CMD0;

// 数据接收控制相关的局部变量与状态机
reg        sdclkl = 1'b0;           // 用于对 sdclk 进行打拍边沿检测
localparam [2:0] RWAIT=3'd0, RDURING=3'd1, RTAIL=3 me / 3'd2,
                 RDONE=3'd3, RTIMEOUT=3'd4;
reg [2:0] sddat_stat = RWAIT;       // 数据接收状态机
reg [31:0] ridx   = 0;              // 数据位/字节接收计数器

// 状态输出赋值
assign     rbusy     = sdcmd_stat != CMD17;             // 只要不在 CMD17 等待命令输入状态，就视为忙
assign     rdone     = sdcmd_stat == READING2 && sddat_stat==RDONE; // 数据帧完整接收完毕时报完成
assign     card_stat = sdcmd_stat;                      // 指示主状态机当前进度

// 例化底层 SD 命令发送/响应接收底层控制模块
sdcmd_ctrl sdcmd_ctrl_i (
    .rstn        ( rstn         ),
    .clk         ( clk          ),
    .sdclk       ( sdclk        ),
    .sdcmd       ( sdcmd        ),
    .clkdiv      ( clkdiv       ),
    .start       ( start        ),
    .precnt      ( precnt       ),
    .cmd         ( cmd          ),
    .arg         ( arg          ),
    .busy        ( busy         ),
    .done        ( done         ),
    .timeout     ( timeout      ),
    .syntaxe     ( syntaxe      ),
    .resparg     ( resparg      )
);

// 辅助任务：快速配置底层命令控制器的输入参数
task set_cmd;
    input _start;
    input [15:0] _precnt;
    input [5:0] _cmd;
    input [31:0] _arg;
begin
    start  <= _start;
    precnt <= _precnt;
    cmd    <= _cmd;
    arg    <= _arg;
end
endtask

//--------------------------------------------------------------------------------------------------------
// 主状态机逻辑：负责 SD 卡的上电初始化流程、识别卡类型以及发起 CMD17 读扇区请求
//--------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn)
    if(~rstn) begin
        set_cmd(0, 16'd0, 6'd0, 32'd0);
        clkdiv      <= SLOWCLKDIV;      // 上电默认使用低速时钟（<400kHz）
        rsectoraddr <= 0;
        rca         <= 0;
        sdv1_maybe  <= 1'b0;
        card_type   <= UNKNOWN;
        sdcmd_stat  <= CMD0;
        cmd8_cnt    <= 0;
    end else begin
        set_cmd(0, 16'd0, 6'd0, 32'd0); // 默认不触发命令（脉冲化逻辑）

        if(sdcmd_stat == READING2) begin
            // 正在接收数据块阶段的异常/完成监控
            if(sddat_stat==RTIMEOUT) begin
                // 数据读取超时，重新下发 CMD17 读扇区请求
                set_cmd(1, 96, 17, rsectoraddr);
                sdcmd_stat <= READING;
            end else if(sddat_stat==RDONE)
                // 读取顺利完成，回到 CMD17 等待下一次用户读请求
                sdcmd_stat <= CMD17;
        end else if(~busy) begin
            // 底层命令控制器处于空闲状态，依据状态机下发相应 SD 命令
            case(sdcmd_stat)
                CMD0    :   set_cmd(1, (SIMULATE?512:64000),  0,  32'h00000000);  // GO_IDLE_STATE: 复位 SD 卡至空闲态
                CMD8    :   set_cmd(1,                 512 ,  8,  32'h000001aa);  // SEND_IF_COND: 检查接口工作条件(VHS=1, check pattern=0xAA)
                CMD55_41:   set_cmd(1,                 512 , 55,  32'h00000000);  // APP_CMD: 告知下一条命令是特定应用命令 ACMD
                ACMD41  :   set_cmd(1,                 256 , 41,  32'h40100000);  // SD_SEND_OP_COND: 发送容量支持信息并询问是否上电完成
                CMD2    :   set_cmd(1,                 256 ,  2,  32'h00000000);  // ALL_SEND_CID: 读取卡身份标识 (CID 寄存器)
                CMD3    :   set_cmd(1,                 256 ,  3,  32'h00000000);  // SEND_RELATIVE_ADDR: 要求卡发布新的相对地址 (RCA)
                CMD7    :   set_cmd(1,                 256 ,  7, {rca,16'h0});    // SELECT/DESELECT_CARD: 选中该卡，使其进入传输状态 (Transfer State)
                CMD16   :   set_cmd(1, (SIMULATE?512:64000), 16,  32'h00000200);  // SET_BLOCKLEN: 设置数据块大小为 512 字节
                CMD17   :   if(rstart) begin                                    // READ_SINGLE_BLOCK: 用户发起读取扇区请求
                                // SDHC 卡按扇区号寻址(rsector)；SDv1/v2 卡按字节寻址(rsector << 9，即乘以 512)
                                set_cmd(1, 96, 17, (card_type==SDHCv2) ? rsector : (rsector<<9) );
                                rsectoraddr <= (card_type==SDHCv2) ? rsector : (rsector<<9);
                                sdcmd_stat <= READING;
                            end
            endcase
        end else if(done) begin
            // 当底层命令控制器执行完命令并返回响应 (done==1) 时，对结果进行分析与状态跳转
            case(sdcmd_stat)
                CMD0    :   sdcmd_stat <= CMD8;
                CMD8    :   if(~timeout && ~syntaxe && resparg[7:0]==8'haa) begin
                                // CMD8 响应成功，说明为 SDv2 或 SDHC 卡
                                sdcmd_stat <= CMD55_41;
                            end else if(timeout) begin
                                // 如果 CMD8 连续 8 次响应超时，推断可能是 SDv1 卡
                                cmd8_cnt <= cmd8_cnt + 3'd1;
                                if(cmd8_cnt == 3'b111) begin
                                    sdv1_maybe <= 1'b1;
                                    sdcmd_stat <= CMD55_41;
                                end
                            end
                CMD55_41:   if(~timeout && ~syntaxe)
                                sdcmd_stat <= ACMD41;
                ACMD41  :   if(~timeout && ~syntaxe && resparg[31]) begin
                                // resparg[31] 为上电完成标志(Busy Bit)。1=初始化完毕
                                // resparg[30] 为 CCS (Card Capacity Status)，1=高容量卡(SDHC/SDXC)，0=标准卡
                                card_type <= sdv1_maybe ? SDv1 : (resparg[30] ? SDHCv2 : SDv2);
                                sdcmd_stat <= CMD2;
                            end else begin
                                // 若卡还在忙于初始化，重复下发 CMD55 + ACMD41 轮询
                                sdcmd_stat <= CMD55_41;
                            end
                CMD2    :   if(~timeout && ~syntaxe)
                                sdcmd_stat <= CMD3;
                CMD3    :   if(~timeout && ~syntaxe) begin
                                rca <= resparg[31:16];         // 从响应高 16 位中提取 SD 卡分配的 RCA 地址
                                sdcmd_stat <= CMD7;
                            end
                CMD7    :   if(~timeout && ~syntaxe) begin
                                clkdiv  <= FASTCLKDIV;         // 初始化完毕，升频至高速时钟运行！
                                sdcmd_stat <= CMD16;
                            end
                CMD16   :   if(~timeout && ~syntaxe)
                                sdcmd_stat <= CMD17;           // 设置块长度成功，进入就绪态，等待读请求
                READING :   if(~timeout && ~syntaxe)
                                sdcmd_stat <= READING2;        // CMD17 命令下发成功，跳转等待 sddat 数据总线传输
                            else
                                set_cmd(1, 128, 17, rsectoraddr); // CMD17 下发失败则重试
            endcase
        end
    end

//--------------------------------------------------------------------------------------------------------
// SD 卡数据线 (sddat0) 串行数据接收逻辑：将串行数据线转换为 512 字节的数据输出接口
//--------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn)
    if(~rstn) begin
        outen      <= 1'b0;
        outaddr    <= 0;
        outbyte    <= 0;
        sdclkl     <= 1'b0;
        sddat_stat <= RWAIT;
        ridx       <= 0;
    end else begin
        outen   <= 1'b0;
        outaddr <= 0;
        sdclkl  <= sdclk;                   // 打拍用于抓取 sdclk 的上升沿

        if(sdcmd_stat!=READING && sdcmd_stat!=READING2) begin
            // 只要不在读扇区状态，强行复位数据接收逻辑
            sddat_stat <= RWAIT;
            ridx       <= 0;
        end else if(~sdclkl & sdclk) begin  // 检测到 sdclk 的上升沿（数据采样点）
            case(sddat_stat)
                RWAIT   : begin
                    // 等待 SD 卡拉低 sddat0 发送数据起始位 (Start Bit = 0)
                    if(~sddat0) begin
                        sddat_stat <= RDURING;
                        ridx       <= 0;
                    end else begin
                        // 超时机制：防止卡由于异常死锁不再发送数据 (预设 1,000,000 时钟周期，约 80ms)
                        if(ridx > 1000000)
                            sddat_stat <= RTIMEOUT;
                        ridx       <= ridx + 1;
                    end
                end
                RDURING : begin
                    // 接收 512 字节的数据内容 (数据按高位 MSB 在前串行吐出)
                    outbyte[3'd7 - ridx[2:0]] <= sddat0;

                    // 每组满 8 位 (1 字节) 即向外输出一个有效数据脉冲
                    if(ridx[2:0] == 3'd7) begin
                        outen   <= 1'b1;
                        outaddr <= ridx[11:3];       // 得到当前字节在扇区中的地址偏移 (0 - 511)
                    end

                    // 512 字节 * 8 bit = 4096 bits。接收完第 4095 位后转入尾部 CRC 接收
                    if(ridx >= 512*8-1) begin
                        sddat_stat <= RTAIL;
                        ridx       <= 0; 
                    end else begin
                        ridx       <= ridx + 1;
                    end
                end
                RTAIL   : begin
                    // 接收 16-bit CRC16 校验码与 1-bit 结束位 (共 8 字节 dummy/CRC 时钟，8*8-1 = 63 bit)
                    if(ridx >= 8*8-1)
                        sddat_stat <= RDONE;
                    ridx       <= ridx + 1;
                end
            endcase
        end
    end

endmodule
```

<pre class="module-diagram" aria-label="sd_reader IP 顶层模块结构图">
sd_reader IP 顶层模块
                       +---------------------------+
                       |         sd_reader         |
                       |                           |
    [ 系统时钟与复位 ] |                           |       [ SD 物理总线接口 ]
-----------------------+                           +-----------------------------------
clk ------------------->|                           | ====> sdclk  (SD卡驱动时钟)
rstn ------------------>|                           | <===> sdcmd  (CMD双向命令/响应总线)
                       |                           | ----> sddat0 (数据线0, 仅FPGA接收)
     [ 用户控制接口 ]   |                           |
-----------------------+                           |       [ SD卡卡状态输出 ]
rstart ---------------->|                           +-----------------------------------
rsector [31:0] -------->|                           | ----> card_stat [3:0] (初始化状态)
                       |                           | ----> card_type [1:0] (识别出的卡类型)
   [ 用户状态/握手 ]   |   +-------------------+   |
-----------------------+   |    sdcmd_ctrl     |   |       [ 扇区数据输出接口 ]
rbusy <-----------------|---|  (底层命令控制器)  |---|-----------------------------------
rdone <-----------------|   +-------------------+   | ----> outen  (数据有效脉冲)
                       |                           | ----> outaddr [8:0] (字节地址0~511)
                       |   +-------------------+   | ----> outbyte [7:0] (读出的字节数据)
                       |   |  DAT 数据串行接收  |   |
                       |   |   & 字节解包逻辑  |   |
                       |   +-------------------+   |
                       +---------------------------+
</pre>



3.sd_file_list_reader.sv文件系统层：

- 保存 512-byte 扇区；
- 解析 MBR/DBR；
- 识别 FAT16/FAT32；
- 扫描根目录；
- 根据 FAT 簇链读取文件；
- 输出 `outen/outbyte`。

它在这里例化 `sd_reader`：

```verilog
//--------------------------------------------------------------------------------------------------------
// 模块名称 : sd_file_list_reader
// 模块类型 : 可综合，IP顶层模块
// 语法标准 : Verilog 2001 (IEEE1364-2001)
// 模块功能 : SD卡主机控制器，负责初始化SD卡、解析根目录文件列表并读取指定文件内容。
//            op=0: 遍历根目录所有文件，通过 list_en, list_name 和 list_file_num 输出文件名列表。
//            op=1: 读取编号为 read_file 的文件内容，通过 outen 和 outbyte 逐字节输出。
//            支持卡类型   : SDv1.1 , SDv2 或 SDHCv2
//            支持文件系统 : FAT16 或 FAT32
//--------------------------------------------------------------------------------------------------------

// FAT32 参考文档: https://www.p-dd.com/chapter3-page6.html

module sd_file_list_reader #(
    // 参数说明：分频系数，用于配合系统时钟频率产生合适速率的SD卡时钟
    parameter      [2:0] CLK_DIV               = 3'd2,          // clk =   0~ 25MHz 时，设置为 3'd1
                                                                // clk =  25~ 50MHz 时，设置为 3 me2
                                                                // clk =  50~100MHz 时，设置为 3'd3
                                                                // clk = 100~200MHz 时，设置为 3'd4
                                                                // ......
    parameter            SIMULATE              = 0,             // 0: 实际硬件使用; 1: 仅用于仿真（完成时会自动 $finish）
    parameter      [1:0] MBR_PARTITION_NUMBER = 2'd2,           // 范围 1..4; 选择包含镜像的目标 MBR 分区号
    parameter      [31:0] DIRECT_PARTITION_LBA = 32'd0          // 非0时：跳过MBR解析，直接将此值作为分区起始LBA扇区号
) (
    // 系统控制接口
    input  wire       rstn,                  // 低电平复位：1为正常工作，0为复位状态
    input  wire       clk,                   // 系统时钟

    // SD卡物理接口 (直接连接至SD卡插槽)，本设计仅使用 SPI/1-bit DAT 模式，不需要 sddat1~sddat3
    output wire       sdclk,                 // SD卡时钟信号
    inout             sdcmd,                 // SD卡命令/响应双向总线
    input  wire       sddat0,                // SD卡数据线0（FPGA仅接收，从不驱动此线）

    // 命令控制接口
    input             op,                    // 操作模式：0 为读取根目录列表，1 为读取指定文件内容。修改后需拉低 rstn 重新启动操作
    input      [11:0] read_file,             // 当 op=1 时，指定要读取的目标文件编号（从0开始计）
    output      [2:0] done,                  // 操作完成指示标志（当状态机到达 DONE 时拉高）

    // 状态输出接口（供用户调试/状态监控使用）
    output wire [3:0] card_stat,             // 显示 SD 卡底层初始化状态
    output wire [1:0] card_type,             // 卡类型识别：0=未识别, 1=SDv1, 2=SDv2, 3=SDHCv2
    output wire [1:0] filesystem_type,       // 解析出的文件系统类型：0=未指定, 1=未识别, 2=FAT16, 3=FAT32 
    output reg        file_found,            // 目标文件查找结果：0=未找到, 1=已找到

    // 根目录文件列表输出接口（仅输出文件，不列出目录项）
    output wire [415:0] list_name,           // 52个字符打包的字符串文件名，byte 0 在低8位 [7:0]
    output     [7:0]  list_namelen,          // 当前列表项文件名的实际字符长度
    output reg [11:0] list_file_num,         // 当前输出文件的内部索引编号：0, 1...
    output            list_en,               // 新解析出一个文件名时输出高电平脉冲

    // 文件内容读取数据输出接口（与 clk 同步）
    output reg        outen,                 // 数据有效使能：当 outen=1 时，outbyte 上的字节数据有效
    output reg  [7:0] outbyte,               // 读取到的文件内容单字节数据

    // 调试端口
    output debug_read_done,                  // 调试：底层扇区读取完成标志
    output [31:0] debug_read_sector_no,      // 调试：当前正在读取的扇区号
    output debug_filesystem_state            // 调试：主状态机当前状态
);

initial file_found = 1'b0;
initial {outen,outbyte} = 0;

// 底层扇区读取控制信号
reg        read_start     = 1'b0;            // 触发底层 sd_reader 读取一个扇区的脉冲
reg  [31:0] read_sector_no = 0;              // 目标读取扇区的绝对 LBA 地址
wire        read_done;                       // 底层 sd_reader 完成 512 字节读取的脉冲信号

assign debug_read_done = read_done;
assign debug_read_sector_no = read_sector_no;

// 底层数据流接口 (由 sd_reader 驱动)
wire        rvalid;                          // 512字节流接收时的字节有效标志
wire [ 8:0] raddr;                           // 当前字节在扇区内的偏移地址 (0 ~ 511)
wire [ 7:0] rdata;                           // 从扇区接收到的字节数据

// FAT文件系统关键参数寄存器
reg  [31:0] rootdir_sector = 0 , rootdir_sector_t;             // 根目录起始扇区号 (仅 FAT16 使用)
reg  [15:0] rootdir_sectorcount = 0 , rootdir_sectorcount_t;   // 根目录占用的总扇区数 (仅 FAT16 使用)

reg  [31:0] curr_cluster = 0 , curr_cluster_t;                // 当前正在读取的簇号 (Cluster Number)

// FAT32 表定位计算：一个扇区包含 128 个 32-bit FAT 项 (2^7 = 128)
wire [ 6:0] curr_cluster_fat_offset;                          // 簇号在 FAT 扇区内的 32-bit 项偏移地址
wire [24:0] curr_cluster_fat_no;                              // 包含该簇号 FAT 项的 FAT 扇区相对偏移
assign {curr_cluster_fat_no,curr_cluster_fat_offset} = curr_cluster;

// FAT16 表定位计算：一个扇区包含 256 个 16-bit FAT 项 (2^8 = 256)
wire [ 7:0] curr_cluster_fat_offset_fat16;                    // 簇号在 FAT 扇区内的 16-bit 项偏移地址
wire [23:0] curr_cluster_fat_no_fat16;                        // 包含该簇号 FAT 项的 FAT 扇区相对偏移
assign {curr_cluster_fat_no_fat16,curr_cluster_fat_offset_fat16} = curr_cluster;

reg  [31:0] target_cluster = 0;               // 从 FAT32 表中检索到的下一个簇号
reg  [15:0] target_cluster_fat16 = 16'h0;     // 从 FAT16 表中检索到的下一个簇号
reg  [ 7:0] cluster_sector_offset=8'h0 , cluster_sector_offset_t;   // 当前在簇内的扇区偏移量 (0 ~ cluster_size-1)

reg  [31:0] file_cluster = 0;                 // 锁定目标文件的起始簇号
reg  [31:0] file_size = 0;                    // 锁定目标文件的总字节大小

reg  [ 7:0] cluster_size = 0 , cluster_size_t;                 // 每簇包含的扇区数 (Sectors Per Cluster)
reg  [31:0] first_fat_sector_no = 0 , first_fat_sector_no_t;   // 第一张 FAT 表的起始绝对扇区号
reg  [31:0] first_data_sector_no= 0 , first_data_sector_no_t;  // 数据区的起始绝对扇区号

reg         search_fat = 1'b0;                // 标志位：1 表示当前正在读取 FAT 表以获取下一个簇号

// 文件系统解析主状态机定义
localparam [2:0] RESET         = 3'd0,        // 复位与初始参数配置状态
                 SEARCH_MBR    = 3 me1,        // 搜索并解析主引导记录 (MBR)
                 SEARCH_DBR    = 3'd2,        // 搜索并解析 DOS 引导扇区 (DBR / Boot Sector)
                 LS_ROOT_FAT16 = 3'd3,        // 遍历解析 FAT16 根目录
                 LS_ROOT_FAT32 = 3'd4,        // 遍历解析 FAT32 根目录
                 READ_A_FILE   = 3'd5,        // 追踪簇链并读取指定文件的数据
                 DONE          = 3'd6;        // 完成所有操作

reg        [2:0] filesystem_state = RESET;
assign debug_filesystem_state = filesystem_state;
assign done = filesystem_state == DONE;       // 处于 DONE 状态时输出高电平

localparam [1:0] UNASSIGNED = 2'd0,           // 未设定
                 UNKNOWN    = 2'd1,           // 未知/不支持的文件系统
                 FAT16      = 2'd2,           // FAT16 文件系统
                 FAT32      = 2'd3;           // FAT32 文件系统

reg        [1:0] filesystem = UNASSIGNED,
                 filesystem_parsed;

assign filesystem_type = filesystem;

//----------------------------------------------------------------------------------------------------------------------
// 循环控制变量
//----------------------------------------------------------------------------------------------------------------------
integer ii, i;

//----------------------------------------------------------------------------------------------------------------------
// 缓存 MBR / DBR 扇区内容（单扇区 512 字节 RAM 块）
//----------------------------------------------------------------------------------------------------------------------
reg [ 7:0] sector_content [0:511];
initial for (ii=0; ii<512; ii=ii+1) sector_content[ii] = 0;

always @ (posedge clk)
    if (rvalid)
        sector_content[raddr] <= rdata;       // 逐字节将底层返回的数据存入本地数组

//----------------------------------------------------------------------------------------------------------------------
// 解析 MBR 或 DBR 数据结构中的关键字段
//----------------------------------------------------------------------------------------------------------------------
// 判断有效引导扇区标志：末尾两字节必须为 0x55AA
wire        is_boot_sector     = ( {sector_content[9'h1FE],sector_content[9'h1FF]}==16'h55AA );
// 判断是否为 DBR：首字节通常为 0xEB 或 0xE9 跳转指令
wire        is_dbr             =    sector_content[0]==8'hEB || sector_content[0]==8'hE9;

// 根据参数选择 MBR 分区表中对应的 16 字节分区表项偏移 (首个 LBA 在 offset+8 处)
localparam [8:0] MBR_START_LBA_OFFSET =
    (MBR_PARTITION_NUMBER == 2'd1) ? 9'h1C6 :
    (MBR_PARTITION_NUMBER == 2'd2) ? 9'h1D6 :
    (MBR_PARTITION_NUMBER == 2'd3) ? 9'h1E6 : 9'h1F6;

// 从 MBR 提取选定分区的起始扇区号 (LBA)
wire [31:0] dbr_sector_no = {
    sector_content[MBR_START_LBA_OFFSET + 9'd3],
    sector_content[MBR_START_LBA_OFFSET + 9'd2],
    sector_content[MBR_START_LBA_OFFSET + 9'd1],
    sector_content[MBR_START_LBA_OFFSET]
};

// DBR 描述信息 (BPB 参数提取)
wire [15:0] bytes_per_sector   =   {sector_content[9'h00C],sector_content[9'h00B]};  // 每扇区字节数，应为 512
wire [ 7:0] sector_per_cluster =    sector_content[9'h00D];                         // 每簇扇区数
wire [15:0] resv_sectors       =   {sector_content[9'h00F],sector_content[9'h00E]};  // 保留扇区数
wire [ 7:0] number_of_fat      =    sector_content[9'h010];                         // FAT 表的副本数量 (通常为 2)
wire [15:0] rootdir_itemcount  =   {sector_content[9'h012],sector_content[9'h011]};  // 根目录项最大数量 (仅 FAT16)

reg  [31:0] sectors_per_fat = 0;
reg  [31:0] root_cluster    = 0;

// 组合逻辑组合解析：判断是 FAT16 还是 FAT32，并提取 FAT 表大小和根目录簇号
always @ (*) begin    
    sectors_per_fat   = {16'h0, sector_content[9'h017], sector_content[9 me6]};
    root_cluster      = 0;
    if(sectors_per_fat>0) begin                     // 若 0x16 处的 FAT16 扇区数 > 0 则判定为 FAT16
        filesystem_parsed = FAT16;
    end else if(sector_content[9'h056]==8'h32) begin  // 检查 0x56 偏移处的字符串特征 (例如 "FAT32   ")
        filesystem_parsed = FAT32;
        sectors_per_fat   = {sector_content[9'h027],sector_content[9'h026],sector_content[9'h025],sector_content[9'h024]};
        root_cluster      = {sector_content[9'h02F],sector_content[9'h02E],sector_content[9'h02D],sector_content[9'h02C]};
    end else begin                                   // 不支持或未识别的文件系统
        filesystem_parsed = UNKNOWN;
    end
end

//----------------------------------------------------------------------------------------------------------------------
// 主控制状态机 (Main FSM)
//----------------------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn)
    if(~rstn) begin           
        filesystem_state <= RESET;
        read_start <= 1'b0;
        read_sector_no <= 0;
        filesystem <= UNASSIGNED;
        search_fat <= 1'b0;
        cluster_size <= 8'h0;
        first_fat_sector_no   <= 0;
        first_data_sector_no  <= 0;
        curr_cluster          <= 0;
        cluster_sector_offset <= 8'h0;
        rootdir_sector        <= 0;
        rootdir_sectorcount   <= 16'h0;
    end else begin
        // 使用临时变量缓存，避免状态机内部阻塞与非阻塞赋值混用带来的逻辑隐患
        cluster_size_t = cluster_size;
        first_fat_sector_no_t  = first_fat_sector_no;
        first_data_sector_no_t = first_data_sector_no;
        curr_cluster_t = curr_cluster;
        cluster_sector_offset_t = cluster_sector_offset;
        rootdir_sector_t = rootdir_sector;
        rootdir_sectorcount_t = rootdir_sectorcount;
    
        read_start <= 1'b0;   // 默认清除扇区读取触发脉冲
        
        if (read_done) begin  // 底层 sd_reader 完成一个扇区的读取时触发状态跃迁
            case(filesystem_state)
            
            // 状态 1: 检查 MBR，找到对应分区的起始扇区地址 (DBR 地址)
            SEARCH_MBR :    if(is_boot_sector) begin
                                filesystem_state <= SEARCH_DBR;
                                if(~is_dbr) read_sector_no <= dbr_sector_no; // 若不是直接的 DBR，跳转到 MBR 指向的分区 DBR 扇区
                            end else begin
                                read_sector_no <= read_sector_no + 1;       // 逐扇区顺序搜寻有效引导区
                            end

            // 状态 2: 解析 DBR 参数，计算 FAT 表和数据区起始 LBA
            SEARCH_DBR :    if(is_boot_sector && is_dbr ) begin
                                if(bytes_per_sector!=16'd512) begin
                                    filesystem_state <= DONE;              // 仅支持 512 字节/扇区，否则终止
                                end else begin
                                    filesystem <= filesystem_parsed;
                                    if(filesystem_parsed==FAT16) begin
                                        cluster_size_t        = sector_per_cluster;
                                        first_fat_sector_no_t = read_sector_no + resv_sectors;
                                        
                                        // 计算 FAT16 根目录区扇区数及起始地址
                                        rootdir_sectorcount_t = rootdir_itemcount / (16'd512/16'd32);
                                        rootdir_sector_t      = first_fat_sector_no_t + sectors_per_fat * number_of_fat;
                                        // 簇编号从 2 开始，因此需要减去 cluster_size * 2 的偏移
                                        first_data_sector_no_t= rootdir_sector_t + rootdir_sectorcount_t - cluster_size_t*2;
                                        
                                        cluster_sector_offset_t = 8'h0;
                                        read_sector_no      <= rootdir_sector_t + cluster_sector_offset_t;
                                        filesystem_state <= LS_ROOT_FAT16;
                                    end else if(filesystem_parsed==FAT32) begin
                                        cluster_size_t        = sector_per_cluster; 
                                        first_fat_sector_no_t = read_sector_no + resv_sectors; 
                                        // 数据区起始 LBA（同样减去前两个保留簇 0 和 1 的偏移）
                                        first_data_sector_no_t= first_fat_sector_no_t + sectors_per_fat * number_of_fat - cluster_size_t * 2;
                                        
                                        curr_cluster_t        = root_cluster;           // FAT32 根目录本质上也是一个簇链
                                        cluster_sector_offset_t = 8'h0;
                                        read_sector_no      <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                        filesystem_state <= LS_ROOT_FAT32;
                                    end else begin
                                        filesystem_state <= DONE;
                                    end
                                end
                            end

            // 状态 3: 遍历 FAT16 根目录
            LS_ROOT_FAT16 :     if(file_found) begin                          // 如果在根目录中匹配到了目标文件
                                    curr_cluster_t = file_cluster;
                                    cluster_sector_offset_t = 8'h0;
                                    read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                    filesystem_state <= READ_A_FILE;         // 状态切换至文件内容读取
                                end else if(cluster_sector_offset_t<rootdir_sectorcount_t) begin
                                    cluster_sector_offset_t = cluster_sector_offset_t + 8'd1;
                                    read_sector_no <= rootdir_sector_t + cluster_sector_offset_t;
                                end else begin
                                    filesystem_state <= DONE;   // 已搜寻完整个根目录区，未找到目标文件
                                end

            // 状态 4: 遍历 FAT32 根目录 (跨簇搜寻)
            LS_ROOT_FAT32 : if(~search_fat) begin
                                if(file_found) begin
                                    curr_cluster_t = file_cluster;
                                    cluster_sector_offset_t = 8'h0;
                                    read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                    filesystem_state <= READ_A_FILE;
                                end else if(cluster_sector_offset_t<(cluster_size_t-1)) begin
                                    cluster_sector_offset_t = cluster_sector_offset_t + 8'd1;
                                    read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                end else begin   // 当前簇遍历完毕，准备读取 FAT 表获取根目录的下一个簇号
                                    search_fat <= 1'b1;
                                    cluster_sector_offset_t = 8'h0;
                                    read_sector_no <= first_fat_sector_no_t + curr_cluster_fat_no;
                                end
                            end else begin       // 已经读取完 FAT 表，获取到了 target_cluster
                                search_fat <= 1'b0;
                                cluster_sector_offset_t = 8'h0;
                                // 检查簇链结束标志 (0x0FFFFFFF 或 0x0FFFFFF8) 或异常簇号
                                if(target_cluster==32'h0FFF_FFFF || target_cluster==32'h0FFF_FFF8 || target_cluster==32'hFFFF_FFFF || target_cluster<2) begin
                                    filesystem_state <= DONE;   // 根目录查寻完毕，未找到目标文件
                                end else begin
                                    curr_cluster_t = target_cluster;
                                    read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                end
                            end

            // 状态 5: 逐簇/逐扇区读取指定文件的内容
            READ_A_FILE  : 
                            if(~search_fat) begin
                                if(cluster_sector_offset_t<(cluster_size_t-1)) begin
                                    cluster_sector_offset_t = cluster_sector_offset_t + 8'd1;
                                    read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                end else begin   // 当前簇数据已全部读完，查询 FAT 表获取下一簇
                                    search_fat <= 1'b1;
                                    cluster_sector_offset_t = 8'h0;
                                    read_sector_no <= first_fat_sector_no_t + (filesystem==FAT16 ? curr_cluster_fat_no_fat16 : curr_cluster_fat_no);
                                end
                            end else begin       // 已通过 FAT 表查询到下一簇的簇号
                                search_fat <= 1'b0;
                                cluster_sector_offset_t = 8'h0;
                                if(filesystem==FAT16) begin
                                    if(target_cluster_fat16>=16'hFFF0 || target_cluster_fat16<16'h2) begin
                                        filesystem_state <= DONE;   // FAT16 文件尾判断，读取完成
                                    end else begin
                                        curr_cluster_t = {16'h0,target_cluster_fat16};
                                        read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                    end
                                end else begin
                                    if(target_cluster==32'h0FFF_FFFF || target_cluster==32'h0FFF_FFF8 || target_cluster==32'hFFFF_FFFF || target_cluster<2) begin
                                        filesystem_state <= DONE;   // FAT32 文件尾判断，读取完成
                                    end else begin
                                        curr_cluster_t = target_cluster;
                                        read_sector_no <= first_data_sector_no_t + cluster_size_t * curr_cluster_t + cluster_sector_offset_t;
                                    end
                                end
                            end
            endcase
        end else begin
            // 状态机在等待底层扇区读取结束时，发出 read_start 启动脉冲
            case (filesystem_state)
                RESET         : begin
                                  if (DIRECT_PARTITION_LBA != 0) begin
                                      // 如果设置了固定分区 LBA，跳过 MBR 识别直接定位到 DBR
                                      read_sector_no <= DIRECT_PARTITION_LBA;
                                      filesystem_state <= SEARCH_DBR;
                                  end else begin
                                      filesystem_state <= SEARCH_MBR;
                                  end
                              end
                SEARCH_MBR    : read_start <= 1'b1;
                SEARCH_DBR    : read_start <= 1'b1;
                LS_ROOT_FAT16 : read_start <= 1'b1;
                LS_ROOT_FAT32 : read_start <= 1'b1;
                READ_A_FILE   : read_start <= 1'b1;
            endcase
        end
        
        // 逻辑更新同步
        cluster_size <= cluster_size_t;
        first_fat_sector_no <= first_fat_sector_no_t;
        first_data_sector_no <= first_data_sector_no_t;
        curr_cluster <= curr_cluster_t;
        cluster_sector_offset <= cluster_sector_offset_t;
        rootdir_sector <= rootdir_sector_t;
        rootdir_sectorcount <= rootdir_sectorcount_t;
    end

// 仅仿真时生效的代码块
generate if (SIMULATE) begin
    always @ (posedge clk)
        if (read_done) begin
        end else begin
            if (filesystem_state == DONE) $finish;   // 状态完成后自动结束 Simulation，综合时会被忽略
        end
end endgenerate

//----------------------------------------------------------------------------------------------------------------------
// 抓取并解析 FAT 表项数据 (获取簇链中的下一簇)
//----------------------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn) begin
    if(~rstn) begin
        target_cluster <= 0;
        target_cluster_fat16 <= 16'h0;
    end else begin
        if(search_fat && rvalid) begin
            if(filesystem==FAT16) begin
                // 从 FAT16 扇区中提取 16-bit 的下一簇簇号 (小端模式)
                if(raddr[8:1]==curr_cluster_fat_offset_fat16)
                    target_cluster_fat16[8*raddr[0] +: 8] <= rdata;
            end else if(filesystem==FAT32) begin
                // 从 FAT32 扇区中提取 32-bit 的下一簇簇号 (小端模式)
                if(raddr[8:2]==curr_cluster_fat_offset)
                    target_cluster[8*raddr[1:0] +: 8] <= rdata;
            end
        end
    end
end

//----------------------------------------------------------------------------------------------------------------------
// 例化底层 SD 卡物理读取驱动模块 sd_reader
//----------------------------------------------------------------------------------------------------------------------
sd_reader #(
    .CLK_DIV    ( CLK_DIV        ),
    .SIMULATE   ( SIMULATE       )
) u_sd_reader (
    .rstn       ( rstn           ),
    .clk        ( clk            ),
    .sdclk      ( sdclk          ),
    .sdcmd      ( sdcmd          ),
    .sddat0     ( sddat0         ),
    .card_type  ( card_type      ),
    .card_stat  ( card_stat      ),
    .rstart     ( read_start     ),
    .rsector    ( read_sector_no ),
    .rbusy      (                ),
    .rdone      ( read_done      ),
    .outen      ( rvalid         ),
    .outaddr    ( raddr          ),
    .outbyte    ( rdata          )
);

//----------------------------------------------------------------------------------------------------------------------
// 目录项解析逻辑 (支持 8.3 短文件名与 VFAT 长文件名 LFN 解析)
//----------------------------------------------------------------------------------------------------------------------
reg         fready = 1'b0;            // 成功解析出一个文件项时拉高 1 个周期
assign list_en = fready;
reg  [ 7:0] fnamelen = 0;
reg  [15:0] fcluster = 0;
reg  [31:0] fsize = 0;
reg  [ 7:0] fname [0:51];
genvar gi;
generate
    for (gi=0; gi<52; gi=gi+1) begin : gen_list_name
        assign list_name[gi*8 +: 8] = fname[gi];  // 展平数组打包输出为 list_name 总线
    end
endgenerate
assign list_namelen = fnamelen;
reg  [ 7:0] file_name [0:51];
reg         isshort=1'b0, islongok=1'b0, islong=1'b0, longvalid=1'b0;
reg         isshort_t   , islongok_t   , islong_t   , longvalid_t   ;
reg  [ 5:0] longno = 6'h0 , longno_t;
reg  [ 7:0] lastchar = 8'h0;
reg  [ 7:0] fdtnamelen = 8'h0 , fdtnamelen_t;
reg  [ 7:0] sdtnamelen = 8'h0 , sdtnamelen_t;
reg  [ 7:0] file_namelen = 8'h0;
reg  [15:0] file_1st_cluster = 16'h0 , file_1st_cluster_t;
reg  [31:0] file_1st_size = 0 , file_1st_size_t;

initial for(i=0;i<52;i=i+1) begin file_name[i]=8'h0; fname[i]=8'h0; end

always @ (posedge clk or negedge rstn) begin
    if(~rstn) begin
        fready<=1'b0;  fnamelen<=8'h0; file_namelen<=8'h0;
        list_file_num <= 12'd0;
        fcluster<=16'h0;  fsize<=0;
        for(i=0;i<52;i=i+1) begin file_name[i]<=8'h0; fname[i]<=8'h0; end
        
        {isshort, islongok, islong, longvalid} <= 4'b0000;
        
        longno     <= 6'h0;
        lastchar   <= 8'h0;
        fdtnamelen <= 8'h0;
        sdtnamelen <= 8'h0;
        file_1st_cluster <= 16'h0;
        file_1st_size <= 0;
    end else begin
        {isshort_t, islongok_t, islong_t, longvalid_t} = {isshort, islongok, islong, longvalid};
        longno_t = longno;
        fdtnamelen_t = fdtnamelen;
        sdtnamelen_t = sdtnamelen;
        file_1st_cluster_t = file_1st_cluster;
        file_1st_size_t = file_1st_size;
        
        fready<=1'b0;  fnamelen<=8'h0;
        fcluster<=16'h0;  fsize<=0;

        if (filesystem_state == SEARCH_MBR) list_file_num <= 0;     // 在开始新的搜索时复位文件计数器

        if( rvalid && (filesystem_state==LS_ROOT_FAT16||filesystem_state==LS_ROOT_FAT32) && ~search_fat ) begin
            // 当前处于根目录区且读入有效字节，依照 32-bit FAT 目录项结构解析
            // 目录项结构: https://www.p-dd.com/chapter3-page26.html
            case (raddr[4:0])
                5'h1A : file_1st_cluster_t[ 0+:8] = rdata;          // 提取文件首簇号低字节
                5'h1B : file_1st_cluster_t[ 8+:8] = rdata;          // 提取文件首簇号高字节
                5'h1C :    file_1st_size_t[ 0+:8] = rdata;          // 提取文件大小 [7:0]
                5'h1D :    file_1st_size_t[ 8+:8] = rdata;          // 提取文件大小 [15:8]
                5'h1E :    file_1st_size_t[16+:8] = rdata;          // 提取文件大小 [23:16]
                5'h1F :    file_1st_size_t[24+:8] = rdata;          // 提取文件大小 [31:24]
            endcase
            
            if(raddr[4:0]==5'h0) begin
                {islongok_t, isshort_t} = 2'b00;
                fdtnamelen_t = 8'h0;  sdtnamelen_t=8'h0;
                
                // 检查首字节：0xE5(已删除文件), 0x2E('.', '..'), 0x00(未使用的空表项)
                if(rdata!=8'hE5 && rdata!=8'h2E && rdata!=8'h00) begin  // 当前目录项有效
                    if(islong_t && longno_t==6'h1)
                        islongok_t = 1'b1;                          // 成功拼接完整长文件名
                    else
                        isshort_t = 1'b1;                           // 作为标准 8.3 短文件名处理
                end
                
                // 长文件名 (LFN) 逻辑检测
                if(rdata[7]==1'b0 && ~islongok_t) begin
                    if(rdata[6]) begin                              // bit 6 为 1 代表长文件名的最后一个片段表项
                        {islong_t,longvalid_t} = 2'b11;
                        longno_t = rdata[5:0];
                    end else if(islong_t) begin
                        if(longno_t>6'h1 && (rdata[5:0]+6'h1==longno_t) ) begin
                            islong_t = 1'b1;
                            longno_t = rdata[5:0];                  // 片段编号递减连续，保持有效
                        end else begin
                            islong_t = 1'b0;
                        end
                    end else
                        islong_t = 1'b0;
                end else
                    islong_t = 1'b0;
            end else if(raddr[4:0]==5'hB) begin             // 偏移 0x0B 处为文件属性 (Attribute)
                if(rdata!=8'h0F)                            // 属性非 0x0F 时说明不是 LFN 属性表项
                    islong_t = 1'b0;
                if(rdata!=8'h20 && rdata != 8'h21)          // 仅解析标准普通文件 (非子目录或卷标)
                    {isshort_t, islongok_t} = 2'b00;
            end else if(raddr[4:0]==5'h1F) begin            // 到达目录项 32 字节末尾，输出解析结果
                if(islongok_t && longvalid_t || isshort_t) begin
                    fready <= 1'b1;                         // 产生有效识别脉冲
                    fnamelen <= file_namelen;
                    list_file_num <= list_file_num + 1;     // 文件编号增加
                    for(i=0;i<52;i=i+1) fname[i] <= (i<file_namelen) ? file_name[i] : 8'h0;
                    fcluster <= file_1st_cluster_t;
                    fsize <= file_1st_size_t;
                end
            end
            
            // 解析长文件名 Unicode 字符 (提取 ASCII 部分)
            if(islong_t) begin
                if(raddr[4:0]>5'h0&&raddr[4:0]<5'hB || raddr[4:0]>=5'hE&&raddr[4:0]<5'h1A || raddr[4:0]>=5'h1C)begin
                    if(raddr[4:0]<5'hB ? raddr[0] : ~raddr[0]) begin
                        lastchar <= rdata;
                        fdtnamelen_t = fdtnamelen_t + 8'd1;
                    end else begin
                        if({rdata,lastchar} == 16'h0000) begin
                            file_namelen <= fdtnamelen_t-8'd1 + (longno_t-8'd1)*8'd13;
                        end else if({rdata,lastchar} != 16'hFFFF) begin
                            if(rdata == 8'h0) begin
                                file_name[fdtnamelen_t-8'd1+(longno_t-8'd1)*8'd13] <= lastchar; 
                            end else begin
                                longvalid_t = 1'b0;
                            end
                        end
                    end
                end
            end 
            
            // 解析标准 8.3 短文件名 (补齐 '.' 符号)
            if(isshort_t) begin
                if(raddr[4:0]<5'h8) begin                   // 主文件名部分 (8字符)
                    if(rdata!=8'h20) begin                  // 忽略空格填充
                        file_name[sdtnamelen_t] <= rdata;
                        sdtnamelen_t = sdtnamelen_t + 8'd1;
                    end
                end else if(raddr[4:0]<5'hB) begin          // 扩展名部分 (3字符)
                    if(raddr[4:0]==5'h8) begin              // 在扩展名前手动添加点 '.'
                        file_name[sdtnamelen_t] <= 8'h2E;   // ASCII 0x2E = '.'
                        sdtnamelen_t = sdtnamelen_t + 8'd1;
                    end
                    if(rdata!=8'h20) begin
                        file_name[sdtnamelen_t] <= rdata;
                        sdtnamelen_t = sdtnamelen_t + 8'd1;
                    end
                end else if(raddr[4:0]==5'hB) begin
                    file_namelen <= sdtnamelen_t;
                end
            end
            
        end
        
        // 逻辑更新同步
        {isshort, islongok, islong, longvalid} <= {isshort_t, islongok_t, islong_t, longvalid_t};
        longno <= longno_t;
        fdtnamelen <= fdtnamelen_t;
        sdtnamelen <= sdtnamelen_t;
        file_1st_cluster <= file_1st_cluster_t;
        file_1st_size <= file_1st_size_t;
    end
end

//----------------------------------------------------------------------------------------------------------------------
// 索引比对逻辑：当 op=1 时，寻找用户要求读取的指定文件编号 read_file
//----------------------------------------------------------------------------------------------------------------------
always @ (posedge clk or negedge rstn)
    if(~rstn) begin
        file_found <= 1'b0;
        file_cluster <= 0;
        file_size <= 0;
    end else begin
        // 由于内部 list_file_num 在检测到新文件项后会加 1（首个文件编号为 1），
        // 外部传入的 read_file 为 0-based 索引，故需要 +1 匹配。
        if (fready && op && list_file_num == (read_file + 12'd1)) begin
            file_found <= 1'b1;               // 匹配成功，标记文件已找到
            file_cluster <= fcluster;          // 锁定起始簇号
            file_size <= fsize;                // 锁定文件总字节数
        end
    end

//----------------------------------------------------------------------------------------------------------------------
// 最终文件内容字节数据输出
//----------------------------------------------------------------------------------------------------------------------
reg [31:0] fptr = 0;                          // 已读取的字节计数指针

always @ (posedge clk or negedge rstn)
    if(~rstn) begin
        fptr <= 0;
        {outen,outbyte} <= 0;
    end else begin
        // 仅在 READ_A_FILE 状态且非 FAT 搜索状态下，将属于文件的 512 字节数据流同步输出
        if(rvalid && filesystem_state==READ_A_FILE && ~search_fat && fptr<file_size) begin
            fptr <= fptr + 1;
            {outen,outbyte} <= {1'b1,rdata};  // 输出有效标志和 1 字节数据
        end else
            {outen,outbyte} <= 0;             // 数据传输完毕或无效时置零
    end

endmodule
```

<pre class="module-diagram" aria-label="sd_file_list_reader IP 模块结构图">
sd_file_list_reader IP 模块

                              +-------------------+
                              | sd_file_list_reader|
      [ 系统时钟与复位 ]       |                   |       [ SD卡物理总线接口 ]
------------------------------+                   +------------------------------
clk  ------------------------>|                   | ====> sdclk (SD卡驱动时钟)
rstn ------------------------>|                   | <===> sdcmd (CMD命令/响应总线)
                              |                   | ----> sddat0 (数据线0,仅接收)
      [ 用户控制输入 ]         |                   |
------------------------------+                   |       [ 运行状态与识别 ]
op -------------------------->|   [ 内部例化:     +------------------------------
read_file [11:0] ------------>|     sd_reader ]   | ----> done [2:0] (操作完成标志)
                              |   +-----------+   | ----> card_stat [3:0] (底层状态)
      [ 根目录列表输出 ]       |   | u_sd_reader   | ----> card_type [1:0] (SD卡类型)
------------------------------+   +-----------+   | ----> filesystem_type [1:0]
list_en <---------------------|         |         | ----> file_found (目标寻找结果)
list_namelen [7:0] <----------|         v         |
list_file_num [11:0] <--------|   [ 内部核心      |       [ 文件内容输出流 ]
list_name [415:0] <-----------|     解析逻辑 ]    +------------------------------
                              |   +-----------+   | ----> outen (字节有效使能)
                              |   | MBR / DBR |   | ----> outbyte [7:0] (文件单字节)
                              |   | 解析引擎  |   |
                              |   +-----------+   |       [ 内部调试接口 ]
                              |         |         +------------------------------
                              |         v         | ----> debug_read_done
                              |   +-----------+   | ----> debug_read_sector_no [31:0]
                              |   | VFAT/LFN  |   | ----> debug_filesystem_state [2:0]
                              |   | 目录项解码|   |
                              |   +-----------+   |
                              |         |         |
                              |         v         |
                              |   +-----------+   |
                              |   | FAT16/32  |   |
                              |   | 簇链追踪  |   |
                              |   +-----------+   |
                              +-------------------+
</pre>

