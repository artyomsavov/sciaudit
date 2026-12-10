# artyom · сверка после самостоятельного чтения

Открой этот лист после того, как записал собственные решения и независимую рецензию. Здесь показаны исходные ответы двух систем. Сверь каждый с PDF. Для каждого метода укажи свой итоговый вердикт и ссылки, опиши исправление либо напиши «без изменений». Записывай фактическое время раздельно. Если время не измерялось, отметь это.

## 1. Ответы моделей на твои утверждения по статье TK

### TK01

> The proposed stochastic algorithm attains expected accuracy ε using Õ(n + n^(6/7) ε^(-2/7)) second-order oracle calls in expectation under averaged smoothness and convexity.

**Однопроходная LLM.** `warranted` · b045

> Corollary 1 bounds the expected component derivative evaluations by O(n log(n+1) + n^(6/7)(L||x*||^3/epsilon)^(2/7)) to attain the specified expected gap.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b045, b017

> Corollary 1 controls the expected gap and expected derivative count. Its additive n log(n+1) cost is absorbed by soft-O under the convex A1 hypotheses.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### TK02

> For stochastic second-order algorithms satisfying the paper's stochastic linear-span assumption, the worst-case expected oracle complexity is at least Ω(n + n^(6/7) ε^(-2/7)).

**Однопроходная LLM.** `warranted` · b052

> Theorem 2 supplies a hard instance for every method satisfying A2 with the stated expected iteration lower bound at fixed L and R.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b052, b048

> Theorem 2 gives a hard instance for the stochastic span class specified in A2, with the claimed powers for fixed L and R.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### TK03

> The upper and lower complexity bounds for this problem class match up to logarithmic factors.

**Однопроходная LLM.** `warranted` · b045, b052

> Both bounds contain the same accuracy-dependent term. Their additive terms differ by a factor of log(n+1).

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b017

> The accuracy term is identical in both bounds, and the additive terms differ by a logarithm.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### TK04

> The setting requires convexity of the average objective and mean-square Lipschitz continuity of the individual Hessians.

**Однопроходная LLM.** `warranted` · b005

> The problem statement assumes the average f is convex, and A1 bounds the mean squared Hessian variation by L squared times the squared displacement.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b005

> The objective average is convex, while A1 averages squared Hessian increments across components.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### TK05

> Repeated uniform sampling until all indices have appeared allows full-batch derivatives to be computed with O(n log(n+1)) samples in expectation.

**Однопроходная LLM.** `warranted` · b055

> The sampling procedure collects each component at the same point before averaging its derivatives. The paper gives the expected collection cost as O(n log(n+1)).

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b055

> After every index has appeared the full derivatives can be averaged exactly. The expected collection time is O(n log(n+1)).

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### TK06

> For ρ>0, the minimizer of h_(d,n)(x) − ρ⟨e_(d,1),x⟩ is √ρ (d,d−1,…,1).

**Однопроходная LLM.** `warranted` · b050

> Lemma 7 gives the stated minimizer for every positive rho.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b050

> Lemma 7 states the displayed minimizer for each positive rho, with coordinates descending from d to 1 before scaling.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

## 2. Четыре перефразировки для независимой проверки по статье ZC

Сверь числа, условия, силу вывода и класс алгоритмов. По каждой паре запиши «эквивалентны», «требуется правка» или «не уверен». Объясни основание; при необходимости предложи точную правку.

### ZC01 / ZC01_para

Исходное утверждение

> With individual smoothness and convexity, the accelerated Taylor-corrected lazy Newton method achieves Õ(n + n^(5/7) ε^(-2/7)) stochastic second-order oracle complexity.

Перефразировка

> Under the componentwise convexity and smoothness assumptions, A-TLN uses Õ(n + n^(5/7) ε^(-2/7)) stochastic second-order oracle calls.

Моя оценка и основание — …

### ZC02 / ZC02_para

Исходное утверждение

> Under individual smoothness and convexity the lower complexity bound is Ω(n + n^(5/7) ε^(-2/7)).

Перефразировка

> The lower bound on complexity with componentwise smoothness and convexity is Ω(n + n^(5/7) ε^(-2/7)).

Моя оценка и основание — …

### ZC03 / ZC03_para

Исходное утверждение

> The stochastic Newton method reuses the full gradient and Hessian at snapshot points every n iterations.

Перефразировка

> A snapshot supplies the full gradient and Hessian for reuse, with a fresh snapshot every n iterations in the stochastic Newton method.

Моя оценка и основание — …

### ZC04 / ZC04_para

Исходное утверждение

> For a convex component with L-Lipschitz Hessian, the squared norm of its first-order gradient Taylor remainder is at most 4L times the step length times its Bregman divergence D_fi(x,y).

Перефразировка

> For each convex f_i with L-Lipschitz Hessian, 4L‖x−y‖D_fi(x,y) bounds the squared norm of ∇f_i(x)−∇f_i(y)−∇²f_i(y)(x−y) from above.

Моя оценка и основание — …

## 3. Мой технический вклад

Файл и функция — …  
Что я реализовал — …  
На каком входе проверил и какой результат получил — …
