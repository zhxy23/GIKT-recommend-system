"""
创建初始数据
"""
import traceback
import numpy as np
import pandas as pd
from scipy import sparse
from . import db
from .entity import User, Question, Skill, Answer

# 通过assist09数据集中的数据初始化mysql数据库
def create_data():
    data = pd.read_csv('app/model/data/assist09_processed.csv', encoding='ISO-8859-1')
    question2idx = np.load('app/model/data/question2idx.npy', allow_pickle=True)
    skill2idx = np.load('app/model/data/skill2idx.npy', allow_pickle=True)
    user2idx = np.load('app/model/data/user2idx.npy', allow_pickle=True)

    # 处理 npy 文件：如果是 0-d array（封装的 dict），用 .item() 取出
    if isinstance(question2idx, np.ndarray) and question2idx.ndim == 0:
        question2idx = question2idx.item()
    if isinstance(skill2idx, np.ndarray) and skill2idx.ndim == 0:
        skill2idx = skill2idx.item()
    if isinstance(user2idx, np.ndarray) and user2idx.ndim == 0:
        user2idx = user2idx.item()

    assert isinstance(skill2idx, dict), f"skill2idx 必须是 dict，实际为 {type(skill2idx)}"
    assert isinstance(question2idx, dict), f"question2idx 必须是 dict，实际为 {type(question2idx)}"
    assert isinstance(user2idx, dict), f"user2idx 必须是 dict，实际为 {type(user2idx)}"

    qs_table = sparse.load_npz('app/model/data/qs_table.npz').toarray()

    # ============================================================
    # 第一步：插入 User 记录
    # user2idx: {原始user_id: 新idx(从0开始)}
    # User.id = 新idx, username = 原始user_id（转为字符串）
    # ============================================================
    print(f'插入 {len(user2idx)} 条 user 记录...')
    user_objs = [
        {
            'id': int(idx),
            'username': str(orig_user_id),
            'password': '',   # assist09 数据集没有密码，留空
            'sex': 0,         # 未知，默认0
            'age': '',
            'role': 1,        # 普通用户
        }
        for orig_user_id, idx in user2idx.items()
    ]
    db.session.bulk_insert_mappings(User, user_objs)

    # ============================================================
    # 第二步：收集并插入 Skill 记录
    # skill2idx: {原始skill_id: 顺序idx(从0开始)}
    # Skill.id = 顺序idx
    # ============================================================
    skills_dict = {}   # s_id (int) -> {'name': ..., 'num_q': ...}

    print('收集 skill 数据...')
    for row in data.itertuples(index=False):
        if pd.api.types.is_float(row[4]) or pd.api.types.is_integer(row[4]):
            orig_skill = int(float(row[4]))
            s_id = int(skill2idx[orig_skill])
            if s_id not in skills_dict:
                skills_dict[s_id] = {
                    'name': row[5],
                    'num_q': int(np.sum(qs_table[:, s_id]))
                }
        else:
            raw_skills = [int(float(s)) for s in str(row[4]).split('_')]
            for orig_skill in raw_skills:
                s_id = int(skill2idx[orig_skill])
                if s_id not in skills_dict:
                    skills_dict[s_id] = {
                        'name': None if not isinstance(row[5], str) else row[5],
                        'num_q': int(np.sum(qs_table[:, s_id]))
                    }

    print(f'插入 {len(skills_dict)} 条 skill 记录...')
    db.session.bulk_insert_mappings(Skill, [
        {'id': int(s_id), 'name': info['name'], 'num_q': info['num_q']}
        for s_id, info in skills_dict.items()
    ])

    # ============================================================
    # 第三步：收集并插入 Question 记录
    # question2idx: {原始problem_id: 新idx(从1开始，0留作padding)}
    # Question.id = 新idx
    # ============================================================
    questions_dict = {}  # q_id (int) -> {'type': ..., 'skills': ...}

    print('收集 question 数据...')
    for row in data.itertuples(index=False):
        q_id = int(question2idx[row[2]])
        if q_id not in questions_dict:
            if pd.api.types.is_float(row[4]) or pd.api.types.is_integer(row[4]):
                orig_skill = int(float(row[4]))
                s_id = int(skill2idx[orig_skill])
                skills_str = str(s_id)
            else:
                raw_skills = [int(float(s)) for s in str(row[4]).split('_')]
                skills_str = ' '.join(str(int(skill2idx[s])) for s in raw_skills)
            questions_dict[q_id] = {
                'type': row[7],
                'skills': skills_str
            }

    print(f'插入 {len(questions_dict)} 条 question 记录...')
    db.session.bulk_insert_mappings(Question, [
        {'id': int(q_id), 'type': info['type'], 'skills': info['skills']}
        for q_id, info in questions_dict.items()
    ])

    # ============================================================
    # 第四步：插入 Answer 记录
    # ============================================================
    print('收集 answer 记录...')
    answer_objs = []
    row_i = 0
    for row in data.itertuples(index=False):
        try:
            q_id = int(question2idx[row[2]])
            user_id = int(user2idx[row[1]])
            answer_objs.append({
                'user_id': user_id,
                'q_id': q_id,
                'correct': int(row[3])
            })
            row_i += 1
        except Exception:
            traceback.print_exc()
            print(f'收集第 {row_i} 条 answer 时失败，开始回滚')
            db.session.rollback()
            return

    print(f'批量插入 {len(answer_objs)} 条 answer 记录...')
    db.session.bulk_insert_mappings(Answer, answer_objs)

    print('开始提交...')
    db.session.commit()
    print(f'提交完成！共处理 {row_i} 条 answer 记录。')
    return
