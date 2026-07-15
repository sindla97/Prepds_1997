from flask import Flask, render_template, request, jsonify
import ast
import pandas as pd
import numpy as np
import traceback
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import r2_score
from pandas.testing import assert_frame_equal

app = Flask(__name__)


def expected_fill_age_median(df):
    out = df.copy()
    out['age'] = pd.to_numeric(out['age'], errors='coerce')
    out['age'] = out['age'].fillna(out['age'].median())
    return out


def expected_fill_text_unknown(df):
    out = df.copy()
    for col in ['name', 'city']:
        out[col] = out[col].replace(r'^\s*$', np.nan, regex=True).fillna('Unknown')
    return out


def expected_trim_and_lower(df):
    out = df.copy()
    out['category'] = out['category'].astype(str).str.strip().str.lower()
    return out


def expected_scale_numeric(df):
    out = df.copy()
    out['score'] = (out['score'] - out['score'].mean()) / out['score'].std(ddof=0)
    return out


def expected_convert_dates(df):
    out = df.copy()
    out['signup_date'] = pd.to_datetime(out['signup_date'], errors='coerce')
    return out


def expected_drop_duplicates_and_fill(df):
    out = df.copy()
    out = out.drop_duplicates(subset=['id']).reset_index(drop=True)
    out['amount'] = pd.to_numeric(out['amount'], errors='coerce').fillna(out['amount'].median())
    return out


def expected_filter_high_salary(df):
    out = df.copy()
    return out[out['salary'] > 80000].reset_index(drop=True)


def expected_groupby_region(df):
    out = df.copy()
    return out.groupby('region', as_index=False)['sales'].mean().rename(columns={'sales': 'avg_sales'})


def expected_merge_orders(df):
    left = pd.DataFrame({'customer_id': [1, 2, 3], 'name': ['A', 'B', 'C']})
    right = pd.DataFrame({'customer_id': [1, 2, 4], 'city': ['NY', 'SF', 'LA']})
    return left.merge(right, on='customer_id', how='left')


def expected_pivot_sales(df):
    out = df.copy()
    return out.pivot_table(index='month', columns='product', values='sales', aggfunc='sum').reset_index()


def expected_sort_and_rank(df):
    out = df.copy()
    out = out.sort_values('score', ascending=False).reset_index(drop=True)
    out['rank'] = np.arange(1, len(out) + 1)
    return out


def normalize_input(value):
    if isinstance(value, pd.DataFrame):
        return value
    if isinstance(value, dict):
        return pd.DataFrame(value)
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value
        if isinstance(parsed, dict):
            return pd.DataFrame(parsed)
        return parsed
    return value


def serialize_input(value):
    if isinstance(value, pd.DataFrame):
        return f"pd.DataFrame({value.to_dict(orient='list')})"
    if isinstance(value, dict):
        return f"pd.DataFrame({value})"
    return value


def serialize_challenge(challenge):
    serialized = dict(challenge)
    serialized['sample_input'] = serialize_input(challenge.get('sample_input'))
    serialized['test_cases'] = [
        {**case, 'input_data': serialize_input(case.get('input_data'))}
        for case in challenge.get('test_cases', [])
    ]
    return serialized


def build_challenges():
    challenges = []

    prep_specs = [
        {
            'title': 'Fill missing age values',
            'difficulty': 'Beginner',
            'instructions': 'Write a function named preprocess that fills missing age values with the median. You can use pandas and sklearn. Keep the rest of the columns intact.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'name': ['Alice', 'Bob', 'Cara'], 'age': [25, None, 30]}",
            'expected_key': 'fill_age_median',
            'test_cases': [
                {'name': 'basic median fill', 'input_data': {'name': ['Alice', 'Bob', 'Cara'], 'age': [25, None, 30]}},
                {'name': 'mixed numeric strings', 'input_data': {'name': ['Drew', 'Emma', 'Finn'], 'age': ['30', ' ', '40']}}
            ]
        },
        {
            'title': 'Clean text columns',
            'difficulty': 'Beginner',
            'instructions': 'Fill blank or whitespace-only values in the name and city columns with Unknown. Use pandas string operations and preserve the DataFrame shape.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'name': ['Alice', ' ', None], 'city': ['', 'NY', None]}",
            'expected_key': 'fill_text_unknown',
            'test_cases': [
                {'name': 'empty strings', 'input_data': {'name': ['Alice', ' ', None], 'city': ['', 'NY', None]}},
                {'name': 'whitespace and nulls', 'input_data': {'name': [' ', 'Bob', ''], 'city': ['LA', ' ', None]}}
            ]
        },
        {
            'title': 'Trim and lowercase categories',
            'difficulty': 'Beginner',
            'instructions': 'Trim whitespace and lowercase the category column so the values become consistent before modeling.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'category': [' Tech ', 'Finance', '  health ']}",
            'expected_key': 'trim_and_lower',
            'test_cases': [
                {'name': 'mixed casing', 'input_data': {'category': [' Tech ', 'Finance', '  health ']}}
            ]
        },
        {
            'title': 'Standardize a numeric column',
            'difficulty': 'Beginner',
            'instructions': 'Create a z-score style standardized version of the score column. Keep the rest of the DataFrame unchanged.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'score': [10, 20, 30, 40]}",
            'expected_key': 'scale_numeric',
            'test_cases': [
                {'name': 'simple numeric feature', 'input_data': {'score': [10, 20, 30, 40], 'id': [1, 2, 3, 4]}}
            ]
        },
        {
            'title': 'Convert date strings',
            'difficulty': 'Beginner',
            'instructions': 'Convert the signup_date column to datetime values. If you use pandas, parse strings carefully and keep missing values as NaT.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'signup_date': ['2024-01-01', '2024/02/01', 'bad-date']}",
            'expected_key': 'convert_dates',
            'test_cases': [
                {'name': 'date strings', 'input_data': {'signup_date': ['2024-01-01', '2024/02/01', 'bad-date']}}
            ]
        },
        {
            'title': 'Drop duplicates and fill amounts',
            'difficulty': 'Easy',
            'instructions': 'Remove duplicate rows by id, then fill missing amounts with the median of the non-missing values.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'id': [1, 1, 2, 3], 'amount': [100, 100, None, 300]}",
            'expected_key': 'drop_duplicates_fill',
            'test_cases': [
                {'name': 'duplicate rows', 'input_data': {'id': [1, 1, 2, 3], 'amount': [100, 100, None, 300]}}
            ]
        },
        {
            'title': 'Handle outliers in a feature',
            'difficulty': 'Easy',
            'instructions': 'Clip extreme values in the price column to the 5th and 95th percentiles so the distribution becomes more stable.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'price': [10, 12, 1000, 15, 13]}",
            'expected_key': 'clip_outliers',
            'test_cases': [
                {'name': 'outlier clipping', 'input_data': {'price': [10, 12, 1000, 15, 13]}}
            ]
        },
        {
            'title': 'Convert booleans from strings',
            'difficulty': 'Easy',
            'instructions': 'Convert the is_active column from strings such as yes/no and true/false into booleans.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'is_active': ['yes', 'no', 'true', 'false']}",
            'expected_key': 'convert_bool',
            'test_cases': [
                {'name': 'string booleans', 'input_data': {'is_active': ['yes', 'no', 'true', 'false']}}
            ]
        },
        {
            'title': 'Create a binary flag',
            'difficulty': 'Easy',
            'instructions': 'Create a new column is_high_value that is True when score is at least 80 and False otherwise.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'score': [70, 80, 90]}",
            'expected_key': 'binary_flag',
            'test_cases': [
                {'name': 'threshold flag', 'input_data': {'score': [70, 80, 90, 95]}}
            ]
        },
        {
            'title': 'Normalize to a 0-1 range',
            'difficulty': 'Easy',
            'instructions': 'Normalize the feature value to a 0-1 range using min-max scaling.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'value': [10, 20, 30]}",
            'expected_key': 'min_max_scale',
            'test_cases': [
                {'name': 'min-max scaling', 'input_data': {'value': [10, 20, 30]}}
            ]
        },
        {
            'title': 'Rename columns for consistency',
            'difficulty': 'Easy',
            'instructions': 'Rename columns with spaces to snake_case so they are easier to model.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'First Name': ['A', 'B'], 'Last Name': ['C', 'D']}",
            'expected_key': 'rename_columns',
            'test_cases': [
                {'name': 'column renaming', 'input_data': {'First Name': ['A', 'B'], 'Last Name': ['C', 'D']}}
            ]
        },
        {
            'title': 'Create month and year columns',
            'difficulty': 'Easy',
            'instructions': 'Extract month and year from a signup_date column and store them as new columns.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'signup_date': ['2024-01-10', '2023-12-01']}",
            'expected_key': 'month_year',
            'test_cases': [
                {'name': 'date extraction', 'input_data': {'signup_date': ['2024-01-10', '2023-12-01']}}
            ]
        },
        {
            'title': 'Impute categorical values with mode',
            'difficulty': 'Easy',
            'instructions': 'Fill missing values in a categorical column with the most frequent value, also known as the mode.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'segment': ['A', None, 'B', 'A']}",
            'expected_key': 'fill_mode',
            'test_cases': [
                {'name': 'categorical mode fill', 'input_data': {'segment': ['A', None, 'B', 'A']}}
            ]
        },
        {
            'title': 'Handle nulls with forward fill',
            'difficulty': 'Medium',
            'instructions': 'Fill missing values in a series by carrying the previous non-null value forward.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'temperature': [10, None, 12, None, 15]}",
            'expected_key': 'ffill',
            'test_cases': [
                {'name': 'forward fill', 'input_data': {'temperature': [10, None, 12, None, 15]}}
            ]
        },
        {
            'title': 'Bin ages into ranges',
            'difficulty': 'Medium',
            'instructions': 'Group ages into buckets such as child, adult, and senior using pandas cut.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'age': [10, 24, 35, 67]}",
            'expected_key': 'bin_age',
            'test_cases': [
                {'name': 'age bins', 'input_data': {'age': [10, 24, 35, 67]}}
            ]
        },
        {
            'title': 'Encode categories with one-hot values',
            'difficulty': 'Medium',
            'instructions': 'Convert a categorical column into one-hot encoded columns while keeping the DataFrame usable for regression.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'color': ['red', 'blue', 'red']}",
            'expected_key': 'one_hot',
            'test_cases': [
                {'name': 'one hot encoding', 'input_data': {'color': ['red', 'blue', 'red']}}
            ]
        },
        {
            'title': 'Create interaction terms',
            'difficulty': 'Medium',
            'instructions': 'Create a new feature that multiplies two numeric columns to represent an interaction.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'x1': [2, 3], 'x2': [4, 5]}",
            'expected_key': 'interaction',
            'test_cases': [
                {'name': 'interaction feature', 'input_data': {'x1': [2, 3], 'x2': [4, 5]}}
            ]
        },
        {
            'title': 'Log-transform skewed data',
            'difficulty': 'Medium',
            'instructions': 'Apply a log transformation to a skewed numeric column and replace non-positive values safely.',
            'starter_code': "import pandas as pd\nimport numpy as np\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'income': [10, 100, 1000, 10000]}",
            'expected_key': 'log_transform',
            'test_cases': [
                {'name': 'log scaling', 'input_data': {'income': [10, 100, 1000, 10000]}}
            ]
        },
        {
            'title': 'Handle missing values with SimpleImputer',
            'difficulty': 'Medium',
            'instructions': 'Use sklearn SimpleImputer to fill missing values in a numeric column. You may also use pandas for the rest.',
            'starter_code': "import pandas as pd\nimport numpy as np\nfrom sklearn.impute import SimpleImputer\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'feature': [1.0, None, 3.0, 4.0]}",
            'expected_key': 'imputer',
            'test_cases': [
                {'name': 'sklearn imputer', 'input_data': {'feature': [1.0, None, 3.0, 4.0]}}
            ]
        },
        {
            'title': 'Create a date feature set',
            'difficulty': 'Medium',
            'instructions': 'Extract day, month, and year from signup_date into new columns and preserve the original column.',
            'starter_code': "import pandas as pd\n\ndef preprocess(df):\n    # Write your solution here\n    return df\n",
            'sample_input': "{'signup_date': ['2024-05-15', '2023-12-01']}",
            'expected_key': 'date_features',
            'test_cases': [
                {'name': 'date feature extraction', 'input_data': {'signup_date': ['2024-05-15', '2023-12-01']}}
            ]
        }
    ]

    for index, spec in enumerate(prep_specs, start=1):
        test_cases = []
        for case in spec['test_cases']:
            case_copy = dict(case)
            case_copy['input_data'] = normalize_input(case.get('input_data', {}))
            test_cases.append(case_copy)

        challenges.append({
            'id': index,
            'title': spec['title'],
            'difficulty': spec['difficulty'],
            'category': 'Data preprocessing',
            'instructions': spec['instructions'] + ' You may also load external datasets from sklearn.datasets or seaborn when prompted.',
            'starter_code': spec['starter_code'],
            'sample_input': normalize_input(spec['sample_input']),
            'func_name': 'preprocess',
            'kind': 'dataframe',
            'expected_key': spec['expected_key'],
            'test_cases': test_cases
        })

    manip_specs = [
        {'title': 'Filter high salary rows', 'difficulty': 'Beginner', 'instructions': 'Return only rows whose salary is greater than 80000.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'name': ['A', 'B', 'C'], 'salary': [70000, 90000, 95000]}", 'expected_key': 'filter_high_salary', 'test_cases': [{'name': 'salary filter', 'input_data': {'name': ['A', 'B', 'C'], 'salary': [70000, 90000, 95000]}}]},
        {'title': 'Aggregate by region', 'difficulty': 'Beginner', 'instructions': 'Group by region and calculate the average sales per region.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'region': ['east', 'west', 'east'], 'sales': [100, 200, 150]}", 'expected_key': 'groupby_region', 'test_cases': [{'name': 'group by region', 'input_data': {'region': ['east', 'west', 'east'], 'sales': [100, 200, 150]}}]},
        {'title': 'Merge customer and order tables', 'difficulty': 'Easy', 'instructions': 'Left-merge customer and order data on customer_id.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'customer_id': [1, 2, 3], 'name': ['A', 'B', 'C']}", 'expected_key': 'merge_orders', 'test_cases': [{'name': 'merge customers', 'input_data': {'customer_id': [1, 2, 3], 'name': ['A', 'B', 'C']}}]},
        {'title': 'Pivot sales by month and product', 'difficulty': 'Easy', 'instructions': 'Pivot the sales data so months are rows and products are columns.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'month': ['Jan', 'Jan', 'Feb'], 'product': ['A', 'B', 'A'], 'sales': [10, 20, 15]}", 'expected_key': 'pivot_sales', 'test_cases': [{'name': 'pivot table', 'input_data': {'month': ['Jan', 'Jan', 'Feb'], 'product': ['A', 'B', 'A'], 'sales': [10, 20, 15]}}]},
        {'title': 'Sort and rank students', 'difficulty': 'Easy', 'instructions': 'Sort the data by score descending and add a dense ranking column.', 'starter_code': "import pandas as pd\nimport numpy as np\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'name': ['A', 'B', 'C'], 'score': [90, 95, 88]}", 'expected_key': 'sort_rank', 'test_cases': [{'name': 'rank rows', 'input_data': {'name': ['A', 'B', 'C'], 'score': [90, 95, 88]}}]},
        {'title': 'Reshape with melt', 'difficulty': 'Medium', 'instructions': 'Melt wide data into a long format with columns variable and value.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'id': [1, 2], 'Q1': [10, 20], 'Q2': [30, 40]}", 'expected_key': 'melt', 'test_cases': [{'name': 'melt wide data', 'input_data': {'id': [1, 2], 'Q1': [10, 20], 'Q2': [30, 40]}}]},
        {'title': 'Create rolling averages', 'difficulty': 'Medium', 'instructions': 'Create a rolling 2-row average over a numeric column.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'value': [1, 3, 5, 7]}", 'expected_key': 'rolling_avg', 'test_cases': [{'name': 'rolling average', 'input_data': {'value': [1, 3, 5, 7]}}]},
        {'title': 'Normalize by group', 'difficulty': 'Medium', 'instructions': 'Within each group, normalize values so the group mean becomes zero.', 'starter_code': "import pandas as pd\nimport numpy as np\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'group': ['A', 'A', 'B', 'B'], 'value': [10, 20, 30, 40]}", 'expected_key': 'group_normalize', 'test_cases': [{'name': 'group normalization', 'input_data': {'group': ['A', 'A', 'B', 'B'], 'value': [10, 20, 30, 40]}}]},
        {'title': 'Create lag features', 'difficulty': 'Medium', 'instructions': 'Build a new column that contains the previous value from the same series.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'value': [10, 12, 15]}", 'expected_key': 'lag_feature', 'test_cases': [{'name': 'lag feature', 'input_data': {'value': [10, 12, 15]}}]},
        {'title': 'Find top customers by total spend', 'difficulty': 'Medium', 'instructions': 'Group by customer and find the total spend, then sort descending.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'customer_id': [1, 1, 2], 'spend': [100, 200, 50]}", 'expected_key': 'top_customers', 'test_cases': [{'name': 'top customers', 'input_data': {'customer_id': [1, 1, 2], 'spend': [100, 200, 50]}}]},
        {'title': 'Map categories to scores', 'difficulty': 'Medium', 'instructions': 'Map categorical labels to numeric values using a dictionary.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'status': ['low', 'medium', 'high']}", 'expected_key': 'map_status', 'test_cases': [{'name': 'category mapping', 'input_data': {'status': ['low', 'medium', 'high']}}]},
        {'title': 'Separate date parts', 'difficulty': 'Medium', 'instructions': 'Convert a datetime column into day, month, and year features.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'date': ['2024-01-15', '2024-02-20']}", 'expected_key': 'date_parts', 'test_cases': [{'name': 'date parts', 'input_data': {'date': ['2024-01-15', '2024-02-20']}}]},
        {'title': 'Replace values using a mapping', 'difficulty': 'Medium', 'instructions': 'Replace coded values such as 1/2/3 with more interpretable labels.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'code': [1, 2, 3]}", 'expected_key': 'replace_values', 'test_cases': [{'name': 'replace codes', 'input_data': {'code': [1, 2, 3]}}]},
        {'title': 'Windowed cumulative sum', 'difficulty': 'Hard', 'instructions': 'Create a cumulative sum over time within the same group.', 'starter_code': "import pandas as pd\n\ndef transform(df):\n    # Write your solution here\n    return df\n", 'sample_input': "{'group': ['A', 'A', 'B', 'B'], 'value': [1, 2, 3, 4]}", 'expected_key': 'cum_sum', 'test_cases': [{'name': 'cumulative sum', 'input_data': {'group': ['A', 'A', 'B', 'B'], 'value': [1, 2, 3, 4]}}]}
    ]

    for index, spec in enumerate(manip_specs, start=21):
        test_cases = []
        for case in spec['test_cases']:
            case_copy = dict(case)
            case_copy['input_data'] = normalize_input(case.get('input_data', {}))
            test_cases.append(case_copy)

        challenges.append({
            'id': index,
            'title': spec['title'],
            'difficulty': spec['difficulty'],
            'category': 'Data manipulation',
            'instructions': spec['instructions'] + ' You can load an external dataset from sklearn.datasets if you want more realistic examples.',
            'starter_code': spec['starter_code'],
            'sample_input': normalize_input(spec['sample_input']),
            'func_name': 'transform',
            'kind': 'dataframe',
            'expected_key': spec['expected_key'],
            'test_cases': test_cases
        })

    model_specs = [
        {'title': 'Build a linear regression baseline', 'difficulty': 'Beginner', 'instructions': 'Train a simple regression model to predict target from feature_1 and feature_2 and return a dictionary with an r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'feature_1': [1, 2, 3, 4], 'feature_2': [2, 4, 6, 8], 'target': [3, 5, 7, 9]}", 'test_cases': [{'name': 'linear dataset', 'input_data': {'feature_1': [1, 2, 3, 4], 'feature_2': [2, 4, 6, 8], 'target': [3, 5, 7, 9]}}], 'threshold': 0.95},
        {'title': 'Improve R² with feature engineering', 'difficulty': 'Easy', 'instructions': 'Create an interaction feature and train a regression model. Return a dictionary with r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x1': [1, 2, 3, 4], 'x2': [2, 4, 6, 8], 'target': [2, 6, 8, 12]}", 'test_cases': [{'name': 'interaction data', 'input_data': {'x1': [1, 2, 3, 4], 'x2': [2, 4, 6, 8], 'target': [2, 6, 8, 12]}}], 'threshold': 0.9},
        {'title': 'Use ridge regression', 'difficulty': 'Easy', 'instructions': 'Train a Ridge regressor and return the achieved r2_score. You can add regularization if needed.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import Ridge\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'feature_1': [0, 1, 2, 3], 'feature_2': [1, 2, 3, 4], 'target': [1, 3, 5, 7]}", 'test_cases': [{'name': 'ridge data', 'input_data': {'feature_1': [0, 1, 2, 3], 'feature_2': [1, 2, 3, 4], 'target': [1, 3, 5, 7]}}], 'threshold': 0.9},
        {'title': 'Train on a real-world-style dataset', 'difficulty': 'Easy', 'instructions': 'Use a small synthetic or sklearn dataset to build a model and return a strong r2_score. You may load sklearn.datasets.load_diabetes.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\nfrom sklearn.datasets import load_diabetes\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "load_diabetes()", 'test_cases': [{'name': 'diabetes-like data', 'input_data': {'age': [20, 30, 40, 50], 'bmi': [20, 25, 30, 35], 'target': [100, 150, 200, 250]}}], 'threshold': 0.8},
        {'title': 'Use train-test split', 'difficulty': 'Medium', 'instructions': 'Split the data into training and test sets before fitting. Return a dictionary with r2_score and the train-test split size.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\nfrom sklearn.model_selection import train_test_split\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [1, 2, 3, 4, 5, 6], 'target': [2, 4, 6, 8, 10, 12]}", 'test_cases': [{'name': 'train-test split', 'input_data': {'x': [1, 2, 3, 4, 5, 6], 'target': [2, 4, 6, 8, 10, 12]}}], 'threshold': 0.9},
        {'title': 'Handle nonlinearity with polynomial features', 'difficulty': 'Medium', 'instructions': 'Create polynomial terms and fit a regression model. Return a dictionary with r2_score.', 'starter_code': "import pandas as pd\nimport numpy as np\nfrom sklearn.preprocessing import PolynomialFeatures\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [0, 1, 2, 3, 4], 'target': [0, 1, 4, 9, 16]}", 'test_cases': [{'name': 'nonlinear target', 'input_data': {'x': [0, 1, 2, 3, 4], 'target': [0, 1, 4, 9, 16]}}], 'threshold': 0.95},
        {'title': 'Predict with a single feature', 'difficulty': 'Medium', 'instructions': 'Fit a model using only one feature and return r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'size': [1, 2, 3, 4], 'target': [2, 4, 6, 8]}", 'test_cases': [{'name': 'single feature', 'input_data': {'size': [1, 2, 3, 4], 'target': [2, 4, 6, 8]}}], 'threshold': 0.95},
        {'title': 'Create a stronger baseline with two features', 'difficulty': 'Medium', 'instructions': 'Use two predictive features and return r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'age': [20, 25, 30, 35], 'hours': [5, 6, 7, 8], 'target': [100, 120, 140, 160]}", 'test_cases': [{'name': 'two-feature regression', 'input_data': {'age': [20, 25, 30, 35], 'hours': [5, 6, 7, 8], 'target': [100, 120, 140, 160]}}], 'threshold': 0.95},
        {'title': 'Tune regularization strength', 'difficulty': 'Hard', 'instructions': 'Try a small grid of alpha values and return the best r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import Ridge\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [1, 2, 3, 4, 5], 'target': [1.5, 2.5, 3.5, 4.5, 5.5]}", 'test_cases': [{'name': 'regularization tuning', 'input_data': {'x': [1, 2, 3, 4, 5], 'target': [1.5, 2.5, 3.5, 4.5, 5.5]}}], 'threshold': 0.95},
        {'title': 'Cross-validate a regression model', 'difficulty': 'Hard', 'instructions': 'Use cross-validation or a validation split, then return a dictionary with r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [1, 2, 3, 4, 5, 6], 'target': [2, 4, 6, 8, 10, 12]}", 'test_cases': [{'name': 'cross-validation', 'input_data': {'x': [1, 2, 3, 4, 5, 6], 'target': [2, 4, 6, 8, 10, 12]}}], 'threshold': 0.95},
        {'title': 'Create a baseline for a larger dataset', 'difficulty': 'Hard', 'instructions': 'Work with a slightly larger synthetic dataset and aim for a strong r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [0, 1, 2, 3, 4, 5, 6], 'target': [1, 2, 3, 4, 5, 6, 7]}", 'test_cases': [{'name': 'larger synthetic set', 'input_data': {'x': [0, 1, 2, 3, 4, 5, 6], 'target': [1, 2, 3, 4, 5, 6, 7]}}], 'threshold': 0.95},
        {'title': 'Improve accuracy with feature scaling', 'difficulty': 'Hard', 'instructions': 'Use scaling before fitting a linear model and return a strong r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x1': [0, 1, 2, 3], 'x2': [10, 20, 30, 40], 'target': [5, 15, 25, 35]}", 'test_cases': [{'name': 'scaled features', 'input_data': {'x1': [0, 1, 2, 3], 'x2': [10, 20, 30, 40], 'target': [5, 15, 25, 35]}}], 'threshold': 0.95},
        {'title': 'Use a pipeline for preprocessing and modeling', 'difficulty': 'Hard', 'instructions': 'Build a pipeline that scales numeric features and trains a regressor. Return r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [1, 2, 3, 4], 'target': [2, 4, 6, 8]}", 'test_cases': [{'name': 'pipeline regression', 'input_data': {'x': [1, 2, 3, 4], 'target': [2, 4, 6, 8]}}], 'threshold': 0.95},
        {'title': 'Fit a random forest regressor', 'difficulty': 'Hard', 'instructions': 'Train a RandomForestRegressor and return a strong r2_score.', 'starter_code': "import pandas as pd\nfrom sklearn.ensemble import RandomForestRegressor\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [0, 1, 2, 3, 4], 'target': [1, 2, 3, 4, 5]}", 'test_cases': [{'name': 'forest regression', 'input_data': {'x': [0, 1, 2, 3, 4], 'target': [1, 2, 3, 4, 5]}}], 'threshold': 0.9},
        {'title': 'Engineer a feature from multiple columns', 'difficulty': 'Hard', 'instructions': 'Create a combined feature and fit a linear model to improve the R² score.', 'starter_code': "import pandas as pd\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x1': [1, 2, 3, 4], 'x2': [10, 20, 30, 40], 'target': [15, 24, 33, 42]}", 'test_cases': [{'name': 'engineered feature', 'input_data': {'x1': [1, 2, 3, 4], 'x2': [10, 20, 30, 40], 'target': [15, 24, 33, 42]}}], 'threshold': 0.95},
        {'title': 'Use a gradient boosting regressor', 'difficulty': 'Hard', 'instructions': 'Train a GradientBoostingRegressor and return a strong r2_score. You can also try feature scaling before the model step.', 'starter_code': "import pandas as pd\nfrom sklearn.ensemble import GradientBoostingRegressor\nfrom sklearn.metrics import r2_score\n\ndef build_model(df):\n    # Write your solution here\n    return {'r2_score': 0.0}\n", 'sample_input': "{'x': [0, 1, 2, 3, 4], 'target': [1, 2, 3, 4, 5]}", 'test_cases': [{'name': 'boosted regression', 'input_data': {'x': [0, 1, 2, 3, 4], 'target': [1, 2, 3, 4, 5]}}], 'threshold': 0.85}
    ]

    for index, spec in enumerate(model_specs, start=35):
        test_cases = []
        for case in spec['test_cases']:
            case_copy = dict(case)
            case_copy['input_data'] = normalize_input(case.get('input_data', {}))
            test_cases.append(case_copy)

        challenges.append({
            'id': index,
            'title': spec['title'],
            'difficulty': spec['difficulty'],
            'category': 'Model building',
            'instructions': spec['instructions'] + ' You can use sklearn datasets such as load_diabetes or fetch_california_housing if you want more depth.',
            'starter_code': spec['starter_code'],
            'sample_input': normalize_input(spec['sample_input']),
            'func_name': 'build_model',
            'kind': 'model',
            'test_cases': test_cases,
            'threshold': spec['threshold']
        })

    return challenges


CHALLENGES = build_challenges()


def expected_for_key(key):
    mapping = {
        'fill_age_median': expected_fill_age_median,
        'fill_text_unknown': expected_fill_text_unknown,
        'trim_and_lower': expected_trim_and_lower,
        'scale_numeric': expected_scale_numeric,
        'convert_dates': expected_convert_dates,
        'drop_duplicates_fill': expected_drop_duplicates_and_fill,
        'clip_outliers': lambda df: df.assign(price=df['price'].clip(lower=df['price'].quantile(0.05), upper=df['price'].quantile(0.95))),
        'convert_bool': lambda df: df.assign(is_active=df['is_active'].map({'yes': True, 'no': False, 'true': True, 'false': False})),
        'binary_flag': lambda df: df.assign(is_high_value=df['score'] >= 80),
        'min_max_scale': lambda df: df.assign(value=(df['value'] - df['value'].min()) / (df['value'].max() - df['value'].min())),
        'rename_columns': lambda df: df.rename(columns=lambda c: c.replace(' ', '_').lower()),
        'month_year': lambda df: df.assign(month=pd.to_datetime(df['signup_date']).dt.month, year=pd.to_datetime(df['signup_date']).dt.year),
        'date_features': lambda df: df.assign(day=pd.to_datetime(df['signup_date']).dt.day, month=pd.to_datetime(df['signup_date']).dt.month, year=pd.to_datetime(df['signup_date']).dt.year),
        'fill_mode': lambda df: df.assign(segment=df['segment'].fillna(df['segment'].mode()[0])),
        'ffill': lambda df: df.assign(temperature=df['temperature'].ffill()),
        'bin_age': lambda df: df.assign(age_bucket=pd.cut(df['age'], bins=[0, 18, 60, 100], labels=['child', 'adult', 'senior'])),
        'one_hot': lambda df: pd.get_dummies(df, columns=['color'], prefix='color'),
        'interaction': lambda df: df.assign(interaction=df['x1'] * df['x2']),
        'log_transform': lambda df: df.assign(income=np.log(df['income'].clip(lower=1))),
        'imputer': lambda df: df.assign(feature=SimpleImputer(strategy='median').fit_transform(df[['feature']]).ravel()),
        'filter_high_salary': expected_filter_high_salary,
        'groupby_region': expected_groupby_region,
        'merge_orders': expected_merge_orders,
        'pivot_sales': expected_pivot_sales,
        'sort_rank': expected_sort_and_rank,
        'melt': lambda df: df.melt(id_vars=['id'], var_name='variable', value_name='value'),
        'rolling_avg': lambda df: df.assign(rolling_avg=df['value'].rolling(2).mean()),
        'group_normalize': lambda df: df.assign(normalized=(df['value'] - df.groupby('group')['value'].transform('mean'))),
        'lag_feature': lambda df: df.assign(previous_value=df['value'].shift(1)),
        'top_customers': lambda df: df.groupby('customer_id', as_index=False)['spend'].sum().sort_values('spend', ascending=False),
        'map_status': lambda df: df.assign(status_score=df['status'].map({'low': 1, 'medium': 2, 'high': 3})),
        'date_parts': lambda df: df.assign(day=pd.to_datetime(df['date']).dt.day, month=pd.to_datetime(df['date']).dt.month, year=pd.to_datetime(df['date']).dt.year),
        'replace_values': lambda df: df.replace({'code': {1: 'low', 2: 'medium', 3: 'high'}}),
        'cum_sum': lambda df: df.assign(cumulative_value=df.groupby('group')['value'].cumsum())
    }
    return mapping.get(key)


@app.route('/')
def index():
    return render_template('index.html', challenge=CHALLENGES[0])

@app.route('/api/challenges')
def challenges_api():
    # return the full list of challenges in one request to improve frontend load
    return jsonify([serialize_challenge(challenge) for challenge in CHALLENGES])


@app.route('/api/challenge')
def challenge_api():
    challenge_id = request.args.get('id', 1, type=int)
    challenge = next((c for c in CHALLENGES if c['id'] == challenge_id), CHALLENGES[0])
    return jsonify(serialize_challenge(challenge))


@app.route('/api/run', methods=['POST'])
def run_code():
    payload = request.get_json(force=True)
    question_id = int(payload.get('question_id', 1))
    code = payload.get('code', '')
    run_mode = payload.get('run_mode', 'tests')
    custom_cases = payload.get('custom_cases', []) or []
    output_lines = []

    try:
        challenge = next((c for c in CHALLENGES if c['id'] == question_id), CHALLENGES[0])
        namespace = {'pd': pd, 'np': np, 'SimpleImputer': SimpleImputer, 'LinearRegression': LinearRegression, 'Ridge': Ridge, 'r2_score': r2_score}
        exec(code, namespace)

        func_name = challenge.get('func_name')
        if not func_name or func_name not in namespace or not callable(namespace[func_name]):
            raise Exception(f'Define a function named {func_name}.')

        cases = []
        if run_mode == 'base_case':
            cases = [
                {
                    'name': 'base case',
                    'input_data': challenge.get('sample_input')
                }
            ]
        else:
            cases = [
                *challenge.get('test_cases', []),
                *[
                    {'name': case.get('name', 'custom case'), 'input_data': normalize_input(case.get('input_data', {}))}
                    for case in custom_cases
                ]
            ]

        results = []
        for case in cases:
            input_data = case.get('input_data', {})
            df = input_data if isinstance(input_data, pd.DataFrame) else normalize_input(input_data)
            if not isinstance(df, pd.DataFrame):
                df = pd.DataFrame(input_data)

            if challenge['kind'] == 'model':
                user_result = namespace[func_name](df)
                if not isinstance(user_result, dict):
                    raise AssertionError(f"{case['name']}: your function must return a dictionary.")
                score = None
                for key in ['r2_score', 'score', 'accuracy', 'r2']:
                    if key in user_result:
                        score = user_result[key]
                        break
                if score is None:
                    raise AssertionError(f"{case['name']}: return a dictionary containing r2_score or accuracy.")
                if score < challenge.get('threshold', 0.0):
                    raise AssertionError(f"{case['name']}: expected a score above {challenge.get('threshold', 0.0)} but got {score}.")
                results.append({'name': case['name'], 'passed': True})
                output_lines.append(f"PASS {case['name']} -> score {score:.3f}")
            else:
                user_result = namespace[func_name](df)
                if not isinstance(user_result, pd.DataFrame):
                    raise AssertionError(f"{case['name']}: your function must return a pandas DataFrame.")
                expected_fn = expected_for_key(challenge.get('expected_key'))
                if expected_fn is None:
                    raise AssertionError(f"{case['name']}: missing expected validator for {challenge['title']}")
                expected = expected_fn(df)
                try:
                    assert_frame_equal(user_result.reset_index(drop=True), expected.reset_index(drop=True), check_dtype=False)
                    results.append({'name': case['name'], 'passed': True})
                    output_lines.append(f"PASS {case['name']}")
                except AssertionError as exc:
                    results.append({'name': case['name'], 'passed': False, 'error': str(exc)})
                    output_lines.append(f"FAIL {case['name']}: {exc}")

        return jsonify({
            'passed': sum(1 for r in results if r['passed']),
            'total': len(results),
            'results': results,
            'output': '\n'.join(output_lines)
        })

    except Exception as exc:
        output_lines.append(f"ERROR: {exc}")
        output_lines.append(traceback.format_exc())
        return jsonify({'passed': 0, 'total': 0, 'results': [], 'output': '\n'.join(output_lines)}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
