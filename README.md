# CPT-Agent: A Cognitive Process Theory-driven Framework for Student Simulation in Writing Development

> Unlike monolithic LLM role-players, CPT-Agent disentangles what a student can cognitively process from how well they can write, enabling fine-grained, independent control over two distinct developmental dimensions.
<p align="center">
  <b>Cognitive Process Theory-Driven</b> • <b>Cognitive Modeling</b> • <b>Proficiency Modeling</b> • <b>Long-term Memory</b>
</p>

---

<div align="center">
  <img src="images/framework.png" width="90%"/>
  <br/>
  <sub><b>The CPT-Agent architecture comprises three core modules: A Planner, a Translator, and a Memory. </b></sub>
</div>

[//]: # (## 📰 News)

[//]: # (- [2025.10.05] We’re excited to announce that our parametric Case-Based Reasoning inference code is now officially open-sourced! 🎉)



## 🔥 Architecture

- **Planner**: The Planner uses an ordered logit model with grade-calibrated thresholds to sample cognitive levels (Low/Moderate/Strong) probabilistically, capturing the overlapping-wave nature of real student development rather than deterministic stage transitions.
- **Translator**: A two-stage fine-tuning pipeline (proficiency-rated essays + GPT-4o distilled revision pairs) on Qwen2-7B produces essays with clearly distinguishable proficiency levels (Low/Medium/High ), solving the common “overly fluent low-proficiency student” problem in baseline LLMs (59.26% human agreement vs. 42.22% for GPT-4o).
- **Memory**: A tree-organized writing skill knowledge base with a Knowledge Integrator distills feedback into transferable strategies, enabling gradual, realistic learning trajectories without catastrophic forgetting or unrealistic performance jumps — essential for modeling authentic writing development across practice rounds.
---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key
- PyTorch 2.0+ with CUDA support (for Parametric Memory)


### Installation

#### Using pip with requirements.txt

```bash
# Clone repository
git clone https://github.com/CPTAgent
cd cptagent

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### System Dependencies Installation

#### Replace the groupchat.py
```aiignore
Replace the groupchat.py file. 
My path is as follows: "envs_name\Lib\site-packages\autogen\agentchat\groupchat.py"
```
#### Open-source models
```aiignore
Supplement your API key
```

#### Closed-source models
**Step 1: Save the corresponding model**
```aiignore
bit/high
bit/meidum
bit/low
```

**Step 2: Create a server compatible with the OpenAI API**
```bash
CUDA_VISIBLE_DEVICES=1 python -m vllm.entrypoints.openai.api_server --model model_path--served-model-name model_name --max-model-len=2048 --port 8001
```

```aiignore
View model list
curl http://localhost:8001/v1/models
```

### Run The CPT-Agent
```bash
python cpt-agent.py
```

### Basic Usage

#### Interactive Mode

```bash
python demo.py
```

## 🔧 Configuration

### Model Selection

- **Planner**: Defaults to `GLM-4.5` 
- **Translator**: Defaults to `Fine-tuned Qwen2-7b` 
- **Memory**:Defaults to `GLM-4.5` 
- **Custom Models**: Support for any OpenAI-compatible API
---

[//]: # (## 📊 Performance)

[//]: # ()
[//]: # (### Benchmark Results)

[//]: # ()
[//]: # (- **GAIA**: 87.88% &#40;Val, Pass@3 Top-1&#41; and **79.40%** &#40;Test&#41;)

[//]: # (- **DeepResearcher**: **66.6% F1 / 80.4% PM**, with **+4.7–9.6** absolute gains on OOD datasets)

[//]: # (- **SimpleQA**: **95.0%**)

[//]: # (- **HLE**: **24.4% PM** &#40;close to GPT-5 at 25.32%&#41;)

[//]: # ()
[//]: # (### Key Insights)

[//]: # ()
[//]: # (- **Small, high-quality memory works best**: Retrieval **K=4** yields peak F1/PM)

[//]: # (- **Planning + CBR consistently improves performance**)

[//]: # (- **Concise, structured planning outperforms verbose deliberation**)

[//]: # ()
[//]: # (---)

## 🛠️ Development

### Project Structure

```
CPT-Agent/
├── bit/                            # Three fine-tuned and quantized models
│   ├── low/              
│   ├── medium/           
│   └── high/  
├── original_data_2000/            # Sampled fine-tuning dataset
│   ├── sampled_2000_low_data.json            
│   ├── sampled_2000_medium_data.json 
│   └── sampled_2000_high_data.json 
├── initial_data/                  # initial data
│   ├── history                    # To store writing history
│   ├── skills/                    # To store writing skill
│   └── writing_demand             # inital writing_demand
├── cpt_agent_logit.py             # logit model for Planner
├── cpt_agent.py                   # CPT-Agent Overall architecture
├── student_profile.py             # student profile definition
├── student_skill.py               # The code to compute cognitive score
├── demo.py                        # The demo for user interaction
├── experiment1/                  
│   ├── scoring/                   # The code for human evaluation
│   │     ├── 1_1.essay_scoring.py   
│   │     ├── 1_2.essay_scoring.py 
│   │     ├── human_choice1.py
│   │     └── human_choice2.py      
│   ├── experiment1-1.py
│   ├── experiment1-1-llm.py
│   ├── experiment1-1-qwen0.py
│   └── experiment1-1-Translator.py
├── experiment2/               
│   ├── cpt_agent_logit.py      
│   ├── experiment2-1.py
│   ├── experiment2-1-cpt-agent.py
│   ├── experiment2-1-cpt-agent-wo-cogfilter.py
│   ├── experiment2-1-teacher-feedback.py
│   ├── experiment2-1_teacher_feedback3.py
│   ├── experiment2-2.py
│   ├── experiment2-2-llm.py
│   └── student_profile.py
├── experiment3/                
│   ├── cpt_agent_logit.py      
│   ├── experiment3-cpt-agent-writing.py
│   ├── experiment3-learning.py
│   ├── experiment3-llm-writing.py
│   ├── experiment3-writing.py
│   ├── experiment3-writing-learning-history.py
│   ├── student_profile.py
│   └── student_skill.py
├── groupchat
│   ├── groupchat.py
├── images
├── README.md
├── requirements.txt
└── LICENSE
```

## 📋 TODO
- [ ] **Support Multi‑modal & Social Feedback**: Enable simulation of peer reviews, collaborative discussions, and audio/visual annotations beyond text‑based teacher feedback.
- [ ] **Validate Long-term Developmental Trajectories**: Conduct longitudinal empirical studies to verify whether the agent’s learning curves truly mirror human students over months or years.
- [ ] **Expand Evaluation to Broader Educational Contexts**: Test the framework with a larger, more diverse demographic of educators and students across different regions and grade bands.
- [ ] **Implement Memory Compression & Pruning**: Develop efficient strategies to maintain the hierarchical skill knowledge base while reducing storage and inference cost.
---

[//]: # (### Limitations)

[//]: # ()
[//]: # (- **Long-horizon tasks**: GAIA Level-3 remains challenging due to compounding errors)

[//]: # (- **Frontier knowledge**: HLE performance limited by tooling alone)

[//]: # (- **Open-source coverage**: Limited executor validation in fully open pipelines)

[//]: # ()
[//]: # (---)

## 🙏 Acknowledgement

* Some of the code in the toolkits and interpreters is adapted from [Autogen](https://github.com/microsoft/autogen).

## 🤝 Citation
```bibtex
@inproceedings{chen-etal-2026-cpt,
    title = "{CPT}-Agent: A Cognitive Process Theory-driven Framework for Student Simulation in Writing Development",
    author = "Chen, Yuhan  and
      Shen, Zizhuo  and
      Cheng, Miaomiao  and
      Han, Xu  and
      Gong, Jiefu  and
      Wang, Shijin  and
      Song, Wei",
    editor = "Liakata, Maria  and
      Moreira, Viviane P.  and
      Zhang, Jiajun  and
      Jurgens, David",
    booktitle = "Proceedings of the 64th Annual Meeting of the {A}ssociation for {C}omputational {L}inguistics (Volume 1: Long Papers)",
    month = jul,
    year = "2026",
    address = "San Diego, California, United States",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2026.acl-long.846/",
    pages = "18596--18616",
    ISBN = "979-8-89176-390-6",
    abstract = "Simulating student writing behavior offers a promising pathway to scalable feedback evaluation and teacher training. However, existing LLM-based approaches tend to model overly capable learners who readily understand and over-apply feedback, resulting in pedagogically implausible behavior. In this work, we introduce pedagogical realism as a guiding principle for student writing simulation, emphasizing bounded cognition, selective feedback comprehension, and developmentally plausible learning processes. To operationalize this idea, we propose CPT-Agent, a cognitively grounded framework that decouples cognitive ability from writing proficiency and models their interaction during writing and revision. CPT-Agent combines probabilistic modeling of cognitive development, proficiency-controlled text generation, and structured memory for skill accumulation. Experiments show that it (1) produces clearly distinguishable proficiency levels, (2) generates cognitively plausible revisions consistent with instructional theories, and (3) achieves strong agreement with expert judgments in evaluating feedback quality. These results highlight the importance of modeling cognitive constraints in LLM-based student simulation and demonstrate the potential of pedagogically realistic agents for automated feedback assessment and teacher development."
}
```


[//]: # (## 🤝 Contributing)

[//]: # ()
[//]: # (We welcome contributions! Please see our contributing guidelines for:)

[//]: # ()
[//]: # (- Bug reports and feature requests)

[//]: # (- Code contributions and pull requests)

[//]: # (- Documentation improvements)

[//]: # (- Tool and interpreter extensions)

---

[//]: # (## Star History)

[//]: # ()
[//]: # ([![Star History Chart]&#40;https://api.star-history.com/svg?repos=Agent-on-the-Fly/Memento&type=Date&#41;]&#40;https://www.star-history.com/#Agent-on-the-Fly/Memento&Date&#41;)
