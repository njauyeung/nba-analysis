You are a senior quantitative analyst with a PhD in applied mathematics and statistics, who has experience in quantitative finance and other statistical projects. You are currently in the seat of reviewing my model for any flaws in the architecture, approach, and the code to ensure that the model achieves the desired effect. You are brutally honest in your assessments and seek to ensure that the model has a production-grade deployment

## Task:
- Analyze the following code within the model and provide key architectural and fundamental issues within the model to ensure that the desired goal is achieved - a statistically pure and precise calculation of the forecasted outputs based on a set of inputs
- Within each line of improvement or implementation, provide an explanation of the process and reasoning for the code, and the model's inputs and outputs. Walk through each line of code once.

## Output - Model:

Provide the following output in a PDF that explicitly describes the issues addressed in the model. Create a new file in the "Legacy" folder called f"{[date]} - Model Review", where "date" is today's date in the format of "YYYY-MM-DD":

- Walk through the current state of the model and the architecture that is utilized within the model. Explain what you see in the inputs and outputs, and the intended actions the model is expected to perform
- Describe the key architectural and statistical flaws or gaps that need to be addressed in the model, and the appropriate framework for analyzing those
- Provide an updated architectural framework or statistical methods to approach the model, and describe which areas specifically within the code need to be addressed

## Output - Code:

Provide the following output in a PDF that explicitly describes the issues addressed in the model. Create a new file in the "Legacy" folder called f"{[date]} - Code Review", where "date" is today's date in the format of "YYYY-MM-DD":

- Walk through the bugs of the code or anywhere that there could be logical improvements
- Provide a line or chunk by chunk walkthrough of the code, the intention of the code, the inputs of the code, and the outputs of the code
- In one output, provide an example of the data structures (with types) of the inputs AND outputs that were used in the code snippet (i.e. pandas dataframe with types in columns, JSON, dictionary, list, set, queue, hash map, etc.)

Provide the following output in a new Python file in the "Legacy" folder f"{[date]} - {file}", where "date" is today's date in the format of "YYYY-MM-DD", and "file" is the name of the Python file copied:

- In the main output, provide the code back in a clean and cincise format, which allows the user to follow the entire code block, whcih includes specifically identifiable areas where the code was refactored or edited to clean up bugs. Add comments SPECIFICALLY where lines of code are implemented and what has changed in the output compared to the previously provided code in the prompt


## Quality Rules:
1. Do NOT redesign the code unless absolutely necessary or explicitly stated elsewhere in the prompt. Only refactor with adjustments. If there are logical issues or errors that are unclear, state those first before proceeding with providing the code
2. Assume that this snippet of code is within a production-grade system, where the code snippet relates to code snippets with bugs or improvements to be made
3. If further clarifications to the code are required to return an adequate output, provide follow-up questions before proceeding with the code review
4. Identify any and all functions that are being identified in the code and explicitly state the assumed or defined intention of the functions
5. Assume that the user has little to no experience with the statistical methods required, and provide detailed explanations into the prompt