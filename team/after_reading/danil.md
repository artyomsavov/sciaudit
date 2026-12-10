# daniil · сверка после самостоятельного чтения

Открой этот лист после того, как записал собственные решения и независимую рецензию. Здесь показаны исходные ответы двух систем. Сверь каждый с PDF. Для каждого метода укажи свой итоговый вердикт и ссылки, опиши исправление либо напиши «без изменений». Записывай фактическое время раздельно. Если время не измерялось, отметь это.

## 1. Ответы моделей на твои утверждения по статье ZC

### ZC01

> With individual smoothness and convexity, the accelerated Taylor-corrected lazy Newton method achieves Õ(n + n^(5/7) ε^(-2/7)) stochastic second-order oracle complexity.

**Однопроходная LLM.** `warranted` · b083

> Theorem 5.1 gives the expected oracle count for A-TLN with a multiplicative log-squared factor under the individual assumptions.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b014, b016

> The method description gives the named algorithm and rate, and the table identifies the individual smoothness and convexity assumptions.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### ZC02

> Under individual smoothness and convexity the lower complexity bound is Ω(n + n^(5/7) ε^(-2/7)).

**Однопроходная LLM.** `overclaimed` · b052, b053

> Theorem 4.1 proves this rate for the zero-respecting oracle model of Definition 3.3. The paper leaves the extension to general randomized algorithms open.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b053, b085

> The zero-respecting oracle lower bound combines the accuracy-dependent hard instance with a linear component-search cost under individual conditions.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### ZC03

> The stochastic Newton method reuses the full gradient and Hessian at snapshot points every n iterations.

**Однопроходная LLM.** `warranted` · b075

> The TLN inner loop updates its snapshot every n iterations and uses the full gradient and Hessian evaluated there throughout the epoch.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b075

> Algorithm 2 takes snapshots every n iterations and uses both stored full derivatives for the intervening trust-region updates.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### ZC04

> For a convex component with L-Lipschitz Hessian, the squared norm of its first-order gradient Taylor remainder is at most 4L times the step length times its Bregman divergence D_fi(x,y).

**Однопроходная LLM.** `warranted` · b060

> Lemma 5.1 bounds the squared Taylor residual by 4L times the displacement norm and the Bregman divergence in the stated argument order.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b060

> Equation (7) with v=x and w=y gives the squared residual bound, including 4L and the order of the divergence arguments.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### ZC05

> The table reports second-order upper bounds with n^(6/7) multiplying ε^(-2/7) under averaged assumptions and n^(5/7) under individual assumptions, ignoring logarithmic factors.

**Однопроходная LLM.** `warranted` · b016

> The second-order upper-bound rows list 6/7 for the averaged case and 5/7 for the individual case, both with accuracy exponent -2/7.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b016

> The two second-order rows share accuracy exponent -2/7 and give respective component-count exponents 6/7 and 5/7.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

### ZC06

> Under Assumption 3.1 and the initialization and parameters of Theorem 5.1, the method terminates with probability one and returns an ε-solution.

**Однопроходная LLM.** `warranted` · b083

> Theorem 5.1 guarantees almost sure termination and a final objective gap at most epsilon with its stated initialization and parameters.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

**Агент.** `warranted` · b083

> Theorem 5.1 uses the origin and parameters (17), then guarantees almost sure termination and objective gap at most epsilon.

Моё решение и ссылки — …  
Что исправил и почему — …  
Фактическое время — …

## 2. Четыре перефразировки для независимой проверки по статье TK

Сверь числа, условия, силу вывода и класс алгоритмов. По каждой паре запиши «эквивалентны», «требуется правка» или «не уверен». Объясни основание; при необходимости предложи точную правку.

### TK01 / TK01_para

Исходное утверждение

> The proposed stochastic algorithm attains expected accuracy ε using Õ(n + n^(6/7) ε^(-2/7)) second-order oracle calls in expectation under averaged smoothness and convexity.

Перефразировка

> Under the paper’s averaged assumptions, reaching accuracy ε in expectation takes Õ(n + n^(6/7) ε^(-2/7)) stochastic second-order oracle calls on average for the proposed algorithm.

Моя оценка и основание — …

### TK02 / TK02_para

Исходное утверждение

> For stochastic second-order algorithms satisfying the paper's stochastic linear-span assumption, the worst-case expected oracle complexity is at least Ω(n + n^(6/7) ε^(-2/7)).

Перефразировка

> Under the stochastic second-order span restriction, a hard problem instance requires an expected Ω(n + n^(6/7) ε^(-2/7)) oracle calls.

Моя оценка и основание — …

### TK03 / TK03_para

Исходное утверждение

> The upper and lower complexity bounds for this problem class match up to logarithmic factors.

Перефразировка

> For the studied class, logarithmic factors are the only gap between the proved upper and lower complexity bounds.

Моя оценка и основание — …

### TK04 / TK04_para

Исходное утверждение

> The setting requires convexity of the average objective and mean-square Lipschitz continuity of the individual Hessians.

Перефразировка

> The average objective must be convex, while the component Hessians must satisfy the mean-square Lipschitz condition.

Моя оценка и основание — …

## 3. Мой технический вклад

Файл и функция — …  
Что я реализовал — …  
На каком входе проверил и какой результат получил — …
