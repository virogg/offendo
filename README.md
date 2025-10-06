# offendo

The “Offendo” utility automates splitting large source-code files into logically coherent fragments. 

It supports three
slicing strategies: 
1. **By methods**: each method/function into its own file. 
2. **By classes**: each class into its own file (nested classes handled recursively). 
3. **By size**: based on specified parameters — for example, that the fragment should
be no more than `n` lines long. However, it should still be divided taking into account semantics (+/- exceeding the
`n`-line limit). \
For example, 
   - `foo(1,b,` fragment is incorrect because it cuts off the call to the arguments  
   - `try { bool b = false; foo(123) }` is incorrect because there are no catch or finally blocks