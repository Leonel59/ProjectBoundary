# PBI-001 — Primary Bibliography Verification Log

**Purpose:** Address Reviewer-2 bibliographic discipline by separating **verified arXiv preprints**, **peer-reviewed proceedings**, and **industry technical reports**, while disambiguating 2026 name collisions (`MemLeak`, `MemCtrl`).  
**Verification Date:** December 31, 2026  

---

## 1. Verified Core References Table

| Citation Key | Title | Authors | Primary Identifier / URL | Publication Status (Strict) | Relation to PBI-001 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `mudgal2026memleak` | *MemLeak: Cross-User Semantic Leakage in Multi-Tenant AI Agent Memory* | P. Mudgal, K. Zhao, G. Zhang, A. Olsen, E. Miller, X. Chu, A. J. Blanken | `arXiv:2610.04195` (`https://arxiv.org/abs/2610.04195`) | **Preprint / OpenReview** *(verify final NeurIPS proceedings page before camera-ready)* | Multi-tenant **User A ↔ User B** vector bleed (70–100%); orthogonal to single-dev Repo A ↔ B |
| `wang2026memleak` | *MemLeak: Diagnosing Information Leaks in Multimodal Agent Memory* | K. Wang, C. Zhang | `arXiv:2606.29788` (`https://arxiv.org/abs/2606.29788`) | **Preprint / OpenReview** *(name collision with `mudgal2026memleak`)* | Multimodal deletion / unlearning; distinct from coding repositories |
| `tong2026memctrl` | *MemCtrl: Do users have control over their agent's memory?* | Y. Tong, J. Zhang, A. Shafran, F. Tramèr, R. Shokri | `arXiv:2612.16892` (`https://arxiv.org/abs/2612.16892`) | **arXiv Preprint** *(Dec 2026 — cite strictly as preprint)* | Explicit user control commands (`Incognito`/`Forget`/`Withhold`, 39.4–64.7% leakage) |
| `dorbala2026memctrl` | *MemCtrl: Using MLLMs as Active Memory Controllers on Embodied Agents* | V. S. Dorbala et al. | `arXiv:2601.20831` (`https://arxiv.org/abs/2601.20831`) | **arXiv Preprint** *(name collision with `tong2026memctrl`)* | Robotics / embodied RL memory gating; out of scope |
| `fan2026vibemembench` | *VibeMemBench: Evaluating Memory Systems for Coding Agents on Real Repository Coding Tasks* | L. Fan et al. | `arXiv:2609.23570` (`https://arxiv.org/abs/2609.23570`) · HF `Tongyi-ConvAI/VibeMemBench` | **arXiv Preprint** *(Sep 2026 — cite strictly as preprint)* | Closest coding-agent memory benchmark; evaluates **utility**, not cross-repo leakage or isolation |
| `wpp2026claudemem` | *What did we work on yesterday? Testing memory for coding agents* | WPP Research | `wpp.com` technical blog | **Industry Engineering Report** *(non-peer-reviewed)* | Documented real `claude-mem` same-folder-name context leak motivating PBI-001 |
| `day2026topology` | *Workspace Topology as an Attack Vector in Agentic Coding Assistants* | A. G. R. Day et al. (Capital One AI Foundations) | arXiv / CAMLIS | **Conference / Preprint** *(confirm CAMLIS proceedings DOI before submission)* | Indirect Prompt Injection (IPI) inside a workspace; orthogonal to cross-repo memory persistence |

---

## 2. Citation Integrity Rules for the PBI-001 Manuscript

1. **Never upgrade a preprint to a conference paper** unless the official proceedings DOI / camera-ready PDF is directly verified.
2. **Always disambiguate `MemLeak` and `MemCtrl`** by citing exact author + `arXiv ID` on first mention.
3. **Cite WPP Research explicitly as an industry engineering report**, not as an academic benchmark.
4. **Pin audited upstream open-source tools by exact version + 40-char Git SHA:**
   - `thedotmack/claude-mem v18.4.0` (`b2ff6bacf4c3dfb51ea72574fff67b87b13a2842`)
   - `mem0ai/mem0 v2.2.1` (`01e71093f862b7a76d83384433f7be3a955da06e`)
   - `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f9761f1428760579209344cbb7cb997`)

---

## 3. Clean BibTeX Entries (Preprint-Honest)

```bibtex
@misc{mudgal2026memleak,
  title  = {MemLeak: Cross-User Semantic Leakage in Multi-Tenant AI Agent Memory},
  author = {Mudgal, Priyanka and Zhao, Kai and Zhang, Guilin and Olsen, Andy and Miller, Ezekiel and Chu, Xu and Blanken, Aletta Johanna},
  year   = {2026},
  eprint = {2610.04195},
  archivePrefix = {arXiv}
}

@misc{tong2026memctrl,
  title  = {MemCtrl: Do users have control over their agent's memory?},
  author = {Tong, Yao and Zhang, Jie and Shafran, Avital and Tram{\`e}r, Florian and Shokri, Reza},
  year   = {2026},
  eprint = {2612.16892},
  archivePrefix = {arXiv}
}

@misc{fan2026vibemembench,
  title  = {VibeMemBench: Evaluating Memory Systems for Coding Agents on Real Repository Coding Tasks},
  author = {Fan, Liyang and others},
  year   = {2026},
  eprint = {2609.23570},
  archivePrefix = {arXiv}
}
```
