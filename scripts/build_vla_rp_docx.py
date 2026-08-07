from __future__ import annotations

import shutil
import os
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from project_paths import output_path


TITLE_CN = "面向端侧AI芯片的 VLA 模型时延感知推理优化与软硬件协同调度方法研究"
TITLE_EN = (
    "Latency-Aware Inference Optimization and Hardware-Software Co-Scheduling "
    "for Vision-Language-Action Models on Edge AI Chips"
)

TEMPLATE = output_path("tmp", "Research_Proposal_template.docx")
if not TEMPLATE.exists():
    TEMPLATE = ROOT / "tmp" / "Research_Proposal_template.docx"

OUT_DIR = output_path("docs")
FINAL = OUT_DIR / "Research Proposal_VLA_latency_aware_inference.docx"
LOCAL_STAGE = Path(os.environ.get("TEMP", str(ROOT / "tmp"))) / "paperlab_rp_build.docx"


def clear_cell(cell) -> None:
    for paragraph in list(cell.paragraphs):
        paragraph._element.getparent().remove(paragraph._element)


def set_run_font(run, *, size: float = 12, bold: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "仿宋_GB2312")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_para_spacing(paragraph, *, after: float = 4, line: float = 1.12) -> None:
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line


def add_paragraph(cell_or_doc, text: str, *, size: float = 12, first_indent: bool = True):
    paragraph = cell_or_doc.add_paragraph()
    set_para_spacing(paragraph)
    if first_indent:
        paragraph.paragraph_format.first_line_indent = Pt(24)
    run = paragraph.add_run(text)
    set_run_font(run, size=size)
    return paragraph


def add_heading(cell, text: str):
    paragraph = cell.add_paragraph()
    set_para_spacing(paragraph, after=5, line=1.1)
    run = paragraph.add_run(text)
    set_run_font(run, size=12, bold=True)
    return paragraph


def set_cell_text(cell, text: str, *, bold: bool = False, font_size: float = 12, align=None) -> None:
    clear_cell(cell)
    paragraph = cell.add_paragraph()
    if align is not None:
        paragraph.alignment = align
    set_para_spacing(paragraph, after=0)
    run = paragraph.add_run(text)
    set_run_font(run, size=font_size, bold=bold)


def set_cell_vertical_center(cell) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    v_align = tc_pr.find(qn("w:vAlign"))
    if v_align is None:
        v_align = OxmlElement("w:vAlign")
        tc_pr.append(v_align)
    v_align.set(qn("w:val"), "center")


def remove_paragraph(paragraph) -> None:
    element = paragraph._element
    parent = element.getparent()
    if parent is not None:
        parent.remove(element)


def remove_template_instructions(doc: Document) -> None:
    markers = [
        "Research Proposal说明",
        "Research Proposal即中文",
        "RP能够清晰地展示",
        "备注：请每位同学",
    ]
    for paragraph in list(doc.paragraphs):
        if any(marker in paragraph.text for marker in markers):
            remove_paragraph(paragraph)


def fill_section(cell, heading: str, paragraphs: list[str]) -> None:
    clear_cell(cell)
    add_heading(cell, heading)
    for paragraph in paragraphs:
        add_paragraph(cell, paragraph)


def build() -> None:
    LOCAL_STAGE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE, LOCAL_STAGE)
    doc = Document(LOCAL_STAGE)
    remove_template_instructions(doc)

    t0 = doc.tables[0]
    set_cell_text(t0.cell(0, 1), "待填写 / To be filled")
    set_cell_text(t0.cell(1, 1), "待填写 / To be filled")
    set_cell_text(t0.cell(2, 1), f"{TITLE_CN}\n{TITLE_EN}", bold=True)
    set_cell_text(t0.cell(3, 1), "2026年8月5日 / 5 August 2026")
    for row in t0.rows:
        for cell in row.cells:
            set_cell_vertical_center(cell)

    set_cell_text(
        doc.tables[1].cell(0, 1),
        f"{TITLE_CN}\n{TITLE_EN}",
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )

    fill_section(
        doc.tables[1].cell(1, 0),
        "1、课题意义及研究现状综述 / Significance of the research topic and literature review",
        [
            "具身智能研究的核心目标，是使智能体能够在真实或仿真的物理环境中理解任务、感知状态并产生连续动作。随着视觉语言模型的发展，Vision-Language-Action（VLA）模型开始成为机器人策略学习的重要路线。RT-2 将机器人动作统一到语言 token 表示中，使互联网规模视觉语言知识能够迁移到机器人控制；Open X-Embodiment 与 RT-X 进一步推动了跨机器人平台的数据共享和策略迁移；Octo、OpenVLA、π0 以及 SmolVLA 等工作则显示，开源通用机器人策略正在从实验室原型走向可复现的模型生态。这些进展说明，VLA 模型已经不仅是机器人学习中的新模型形式，也正在成为端侧具身智能系统的重要计算负载。",
            "然而，VLA 模型在端侧部署时面临的主要矛盾并不只是模型精度问题，而是闭环控制对时延稳定性的要求与端侧 AI 芯片资源受限之间的矛盾。机器人控制系统通常以固定频率接收传感器输入并产生动作，单次推理的平均时延并不能充分反映系统风险。若尾部时延过高，即使大多数时刻能够及时输出动作，也可能在环境变化、输入复杂或缓存失效时出现控制滞后。对于边缘 SoC、嵌入式 GPU、NPU 或低功耗 AI 加速器而言，算力、片上缓存、外部内存带宽、显存容量和功耗预算共同限制了 VLA 推理过程。因此，端侧 VLA 部署需要从模型压缩进一步走向硬件感知的推理组织与调度。",
            "已有研究为该问题提供了基础。一类工作侧重量化与低比特推理，例如 LLM.int8、AWQ 以及 bitsandbytes 相关方法，它们通过降低权重或激活表示位宽减少显存和访存压力。另一类工作围绕视觉 token、KV cache 或动作序列冗余展开，例如 VLA-Cache 与 EfficientVLA 尝试复用相邻帧或中间状态，FAST 则从动作 token 化角度减少高频控制下的序列长度。还有一些工作开始讨论更小型的 VLA 模型和面向边缘设备的部署方式。这些研究说明 VLA 高效推理具有明确价值，但多数方法仍以固定压缩策略或单一加速模块为主，对不同硬件画像、不同实时截止时间以及场景动态变化之间的关系讨论不足。",
            "本研究拟在上述工作的基础上，将问题界定为端侧 AI 芯片约束下的 VLA 推理时延感知优化。与重新训练大型 VLA 模型不同，本研究关注已经训练好的开源 VLA 或 VLA-like 模型在给定硬件资源和控制截止时间下如何组织推理过程。研究将围绕视觉编码、跨模态计算、动作解码和后处理等阶段进行时延剖析，进而分析输入分辨率、量化精度、缓存复用和动作输出步长等因素对尾部时延、显存占用和动作质量的影响。该问题既具有端侧 AI 芯片方向的应用背景，也保留了可由 Python/PyTorch 和远程 GPU 实验完成的可行性。",
        ],
    )

    fill_section(
        doc.tables[2].cell(0, 0),
        "2、课题研究目标、研究问题和拟解决的关键问题 / Research objectives, questions and key issues to be solved",
        [
            "本研究的总体目标，是提出一种面向端侧 AI 芯片的 VLA 模型时延感知推理优化与软硬件协同调度方法。该方法不以训练新的大型基础模型为前提，而是在已有 VLA 模型和候选轻量化配置的基础上，根据端侧硬件画像、实时截止时间和输入状态变化选择合适的推理配置，使模型在动作质量可接受的条件下降低尾部时延和超时概率。",
            "围绕这一目标，研究首先需要回答 VLA 推理负载在硬件层面的主要瓶颈来自何处。视觉编码阶段通常受输入分辨率和视觉 token 数量影响，语言与动作解码阶段则与序列长度、缓存命中情况和精度设置有关。不同阶段对算力和访存的依赖不同，因而在 GPU、边缘 SoC 或 NPU-like 设备画像下可能表现出不同的瓶颈结构。只有建立较清晰的阶段级剖析结果，后续调度策略才具有可解释性。",
            "其次，研究需要建立时延与动作质量之间的折中关系。端侧推理优化不能仅报告模型变小或平均速度提升，还需要说明在不同 deadline 下模型是否能够稳定输出动作，以及轻量化配置是否引起明显的动作偏差。为此，本研究拟同时考察 p50、p95、p99 时延、deadline miss rate、峰值显存、动作误差、轨迹偏差和仿真成功率或离线 replay 指标。若仿真环境配置受限，离线动作一致性与轨迹偏差将作为保底评价指标；若 LIBERO 或 SIMPLER 环境顺利运行，则进一步补充任务成功率。",
            "最后，研究需要解决动态配置选择问题。固定 4-bit 量化、固定低分辨率或固定 action chunk 虽然实现简单，但难以适应不同场景变化和不同实时预算。本研究拟构建一个候选配置集合，将分辨率、精度、缓存策略和动作输出步长视为可调变量，并在给定硬件画像和 deadline 的条件下选择预计时延满足约束且动作质量损失较小的配置。该问题是软硬件协同调度的核心，也是本文区别于单点模型压缩实验的主要研究对象。",
        ],
    )

    fill_section(
        doc.tables[2].cell(1, 0),
        "3、拟采取的研究方法及其可行性分析 / Research methods and feasibility analysis",
        [
            "研究方法拟按“负载剖析、硬件画像、配置选择、实验验证”的顺序展开。首先，在开源 VLA 或轻量 VLA-like 模型上构建可复现推理脚本，将一次推理过程拆分为图像预处理、视觉编码、跨模态特征处理、动作解码和后处理等阶段。每个阶段将记录 warmup 后的 CUDA Event 计时、整体端到端时延、峰值显存和输入配置。通过对不同图像分辨率、精度设置、动作输出步长和缓存策略进行实验，可以得到 VLA 推理过程的阶段级时延画像。",
            "在硬件建模方面，本研究不直接进行 RTL 设计或复杂芯片级仿真，而是采用面向系统研究的硬件画像方法。硬件画像主要描述可用算力、显存或内存容量、访存带宽约束和目标 deadline 等信息。远程 RTX 4090 服务器用于完成真实模型推理和大批量 profiling，本地计算机用于结果整理和论文写作。对于 Jetson、边缘 GPU 或 NPU-like 平台，在暂时无法全部实测的情况下，可先通过已有 profiling 结果和约束参数构造设备画像，用于比较不同资源条件下调度策略的变化。这样的处理方式能够体现端侧 AI 芯片研究中的资源约束，同时避免研究进度被底层硬件仿真工具阻塞。",
            "在优化策略方面，本研究拟建立一个轻量的时延感知配置选择器。候选配置由输入分辨率、量化精度、缓存或 token 复用策略、动作 chunk 长度等变量组成。系统首先根据离线 profiling 结果估计每个配置的时延分布和动作质量损失，再根据当前 deadline、历史推理耗时和输入变化程度选择配置。该策略的目标不是追求单一配置在所有场景下最优，而是在不同实时约束下维持稳定控制频率，并尽量减少动作误差。若实验时间允许，将进一步比较查表式策略、简单回归预测和启发式 Pareto 前沿选择三种实现方式。",
            "实验部分拟设置固定 FP16 推理、固定低比特量化、固定低分辨率、固定 action chunk 以及本文时延感知策略作为对照。主要指标包括端到端 p50、p95、p99 时延，deadline miss rate，峰值显存，动作误差，轨迹偏差和有效控制频率。实验将优先在开源模型上完成离线 replay 和推理时延评价；若 LIBERO 或 SIMPLER 能够在可控时间内配置成功，则补充任务成功率作为更强证据。这样设计的原因在于，前期报告阶段需要保证研究路径可完成，而不是把主要贡献押在真实机械臂或复杂仿真环境是否顺利上。",
            "从可行性看，本研究所需工具主要为 Python、PyTorch、Transformers、bitsandbytes、torch.profiler、CUDA Event、pandas 和 matplotlib，与本人已有软件基础相匹配。当前已具备本地 Anaconda 环境和远程 GPU 服务器，可承担模型加载、推理计时、低比特推理、日志整理和图表生成工作。即使 OpenVLA 7B 在依赖或显存方面出现不稳定，也可以切换到 SmolVLA、LeRobot 或轻量 VLA-like pipeline 作为主实验对象，并保留 OpenVLA 的小规模补充实验。因此，本课题在工作量和技术路径上具有可控性。",
        ],
    )

    fill_section(
        doc.tables[3].cell(0, 0),
        "4、课题的创新性 / Innovation of the proposed research",
        [
            "本研究的创新性主要体现在问题建模和评价方式上。现有 VLA 高效化研究多从模型压缩、token 裁剪或缓存复用等单一技术切入，而本研究将端侧 AI 芯片上的 VLA 推理视为受硬件资源和控制 deadline 共同约束的调度问题。该视角使研究重点从“模型是否更小”转向“在给定硬件条件下能否稳定满足闭环控制时延要求”。对于具身智能任务而言，尾部时延、超时率和动作稳定性比单次平均推理时间更能反映部署风险。",
            "在方法上，本文拟将分辨率、精度、缓存复用和动作输出步长统一到候选配置空间中，通过离线 profiling 与在线状态估计进行配置选择。这种方法并不依赖重新训练大型模型，因而更适合短周期研究和端侧部署场景。与固定量化或固定降分辨率相比，动态配置选择能够根据实时预算和场景变化调整推理负载，更符合软硬件协同优化的思想。",
            "在实验贡献上，本文将尝试建立一套面向 VLA 推理的 latency-quality trade-off 评价流程。该流程同时关注系统指标和策略质量指标，能够为后续研究比较不同硬件画像、模型规模和轻量化策略提供依据。若后续继续开展异构端侧芯片与联邦学习方向研究，本课题中的硬件画像、时延测量和约束优化方法也可以迁移到客户端选择、模型宽度分配和通信计算协同优化中。",
        ],
    )

    fill_section(
        doc.tables[3].cell(1, 0),
        "5、计划进度、预期成果 / Research schedule and expected outcomes",
        [
            "本研究计划以八周左右完成第一篇论文的主要实验和初稿。第一阶段为第1至第2周，重点完成核心文献阅读、模型候选比较和推理脚本搭建，目标是跑通至少一种真实或轻量 VLA 模型的最小推理流程，并形成阶段级时延记录。第二阶段为第3至第4周，重点完成固定配置基线实验，比较 FP16、低比特量化、低分辨率和不同 action chunk 长度对时延及动作输出的影响，同时形成第一版时延与动作质量折中图。",
            "第三阶段为第5至第6周，重点实现时延感知配置选择器，并在不同 deadline 和硬件画像下完成主实验。该阶段需要同时补充消融实验，观察去除动态选择、去除输入变化感知或固定某一配置变量后结果如何变化。第四阶段为第7至第8周，重点整理图表、完善实验设置说明和完成论文初稿。若前期实验进展顺利，将继续补充 LIBERO 或 SIMPLER 仿真任务成功率；若仿真环境配置时间超出预期，则以离线 replay、动作误差和轨迹偏差作为主要质量评价。",
            "预期成果包括一套可复现的 VLA 推理时延剖析脚本，一种面向端侧 AI 芯片画像的时延感知推理配置选择方法，以及若干组反映 latency-quality trade-off 的实验图表。论文层面预期完成完整初稿，内容包括研究背景、相关工作、方法、实验设置、结果分析和局限性讨论。较稳妥的目标是形成中文会议、中文核心或英文 workshop 级别的可投稿论文；若真实 VLA 与仿真实验均取得稳定结果，再进一步考虑更高水平投稿或扩展为后续工作。",
        ],
    )

    fill_section(
        doc.tables[3].cell(2, 0),
        "6、与本课题有关的工作积累、已有的研究工作成绩 / Prior experience and accomplished achievements",
        [
            "本人已具备 Python、PyTorch 和深度学习环境配置基础，能够完成模型加载、张量计算、实验脚本编写、日志整理和结果绘图。此前对联邦学习和端侧异构约束已有一定接触，理解资源受限设备中计算、通信和模型精度之间存在折中关系。这些基础虽不足以支撑从零开展芯片设计或硬件仿真，但可以支撑本课题中以推理 profiling、硬件画像和配置调度为核心的系统实验。",
            "在实验条件方面，目前已完成本地 Anaconda 环境、Jupyter 分析环境和远程 GPU 服务器的初步配置，并完成过合成 VLA-like pipeline 的 latency smoke test。这说明从实验运行、结果保存到图表分析的基本路径已经打通。后续工作的重点将转向真实开源 VLA 或轻量 VLA 模型的推理复现、阶段级时延剖析和动态配置策略实现。",
            "本课题也与后续第二篇论文方向具有连续性。第一篇研究中形成的硬件画像、时延测量和约束优化方法，可进一步用于异构端侧芯片条件下的联邦学习与轻量模型协同优化。两篇工作共同围绕端侧智能系统中的硬件感知优化展开，前者侧重推理阶段，后者侧重训练协同和模型分配，从而形成较一致的研究主线。",
        ],
    )

    doc.add_page_break()
    heading = doc.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(heading, after=7)
    run = heading.add_run("参考文献 / References")
    set_run_font(run, size=14, bold=True)

    references = [
        "Zitkovich B. et al. RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control. Proceedings of the 7th Conference on Robot Learning, PMLR 229, 2023.",
        "Open X-Embodiment Collaboration. Open X-Embodiment: Robotic Learning Datasets and RT-X Models. arXiv:2310.08864, 2023.",
        "Octo Model Team. Octo: An Open-Source Generalist Robot Policy. Robotics: Science and Systems, 2024.",
        "Kim M. J. et al. OpenVLA: An Open-Source Vision-Language-Action Model. Proceedings of the 8th Conference on Robot Learning, PMLR 270:2679-2713, 2024.",
        "Black K. et al. π0: A Vision-Language-Action Flow Model for General Robot Control. arXiv:2410.24164, 2024.",
        "Liu B. et al. LIBERO: Benchmarking Knowledge Transfer in Lifelong Robot Learning. NeurIPS Dataset and Benchmark Track, 2023.",
        "Li X. et al. Evaluating Real-World Robot Manipulation Policies in Simulation. Proceedings of the 8th Conference on Robot Learning, 2024.",
        "Hugging Face. LeRobot Documentation: state-of-the-art machine learning for real-world robotics. 2026.",
        "Hugging Face. SmolVLA: Efficient Vision-Language-Action Model trained on LeRobot Community Data. Hugging Face Blog, 2025.",
        "Dettmers T. et al. GPT3.int8(): 8-bit Matrix Multiplication for Transformers at Scale. NeurIPS, 2022.",
        "Lin J. et al. AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration. MLSys, 2024.",
        "Pertsch K. et al. FAST: Efficient Action Tokenization for Vision-Language-Action Models. arXiv:2501.09747, 2025.",
        "Xu S. et al. VLA-Cache: Towards Efficient Vision-Language-Action Model via Adaptive Token Caching in Robotic Manipulation. arXiv:2502.02175, 2025.",
        "EfficientVLA: Training-Free Acceleration and Compression for Vision-Language-Action Models. arXiv:2506.10100, 2025.",
        "Budzianowski P. et al. EdgeVLA: Efficient Vision-Language-Action Models. arXiv:2507.14049, 2025.",
        "PyTorch Contributors. torch.profiler and torch.cuda.Event documentation, accessed 2026-08-05.",
    ]
    for idx, ref in enumerate(references, 1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Pt(18)
        paragraph.paragraph_format.first_line_indent = Pt(-18)
        set_para_spacing(paragraph, after=2, line=1.0)
        ref_run = paragraph.add_run(f"[{idx}] {ref}")
        set_run_font(ref_run, size=10.5)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        if run.text:
                            size = run.font.size.pt if run.font.size else 12
                            set_run_font(run, size=size, bold=run.bold)

    doc.save(LOCAL_STAGE)
    print(LOCAL_STAGE)


if __name__ == "__main__":
    build()
