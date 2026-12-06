# -*- coding: utf-8 -*-
"""四六级高频词学习：词卡、音标释义例句、散装谐音助记、单元分组与测验判定。

字段：(word, phonetic, pos, meaning, example, hint, unit)
"""
import random

# 主题单元：key -> 中文名
UNITS = {
    "campus": "校园学习",
    "feeling": "情感态度",
    "life": "日常工作",
    "action": "成长行动",
    "society": "社会文化",
}

# (word, phonetic, pos, meaning, example, hint 散装谐音助记, unit)
WORD_LIST = [
    ("abandon", "/əˈbændən/", "v.", "放弃；抛弃", "Never abandon your dreams.", "啊板凳", "action"),
    ("ability", "/əˈbɪləti/", "n.", "能力；才能", "She has the ability to lead.", "额比勒提", "campus"),
    ("absorb", "/əbˈzɔːb/", "v.", "吸收；理解", "Plants absorb water from soil.", "额布索布", "campus"),
    ("academic", "/ˌækəˈdemɪk/", "adj.", "学术的；学院的", "The academic year begins in September.", "阿克戴米克", "campus"),
    ("accomplish", "/əˈkʌmplɪʃ/", "v.", "完成；实现", "We accomplished the task on time.", "额康普里什", "action"),
    ("adapt", "/əˈdæpt/", "v.", "适应；改编", "It takes time to adapt to a new city.", "额戴普特", "action"),
    ("adequate", "/ˈædɪkwət/", "adj.", "充足的；适当的", "The food supply is adequate for the winter.", "艾迪克韦特", "life"),
    ("admire", "/ədˈmaɪə/", "v.", "钦佩；欣赏", "I admire her courage.", "额德迈尔", "feeling"),
    ("ambition", "/æmˈbɪʃn/", "n.", "雄心；抱负", "His ambition is to be a doctor.", "安比申", "action"),
    ("analyze", "/ˈænəlaɪz/", "v.", "分析", "Let's analyze the data together.", "安娜莱兹", "campus"),
    ("anxious", "/ˈæŋkʃəs/", "adj.", "焦虑的；渴望的", "She felt anxious about the exam.", "安克舍斯", "feeling"),
    ("apparent", "/əˈpærənt/", "adj.", "明显的；表面的", "It is apparent that he is tired.", "额帕伦特", "society"),
    ("appreciate", "/əˈpriːʃieɪt/", "v.", "欣赏；感激", "I really appreciate your help.", "额普里希艾特", "feeling"),
    ("approach", "/əˈprəʊtʃ/", "v./n.", "接近；方法", "We need a new approach to the problem.", "额普罗奇", "action"),
    ("appropriate", "/əˈprəʊpriət/", "adj.", "适当的；合适的", "Wear appropriate clothes for the interview.", "额普罗普里艾特", "life"),
    ("arrange", "/əˈreɪndʒ/", "v.", "安排；整理", "I'll arrange a meeting for tomorrow.", "额瑞恩吉", "life"),
    ("aspect", "/ˈæspekt/", "n.", "方面；外观", "We considered every aspect of the plan.", "艾斯佩克特", "society"),
    ("assume", "/əˈsjuːm/", "v.", "假设；承担", "I assume you know the truth.", "额休姆", "campus"),
    ("attach", "/əˈtætʃ/", "v.", "附上；使依恋", "Please attach a photo to the form.", "额塔奇", "life"),
    ("attitude", "/ˈætɪtjuːd/", "n.", "态度；看法", "A positive attitude helps a lot.", "艾提图德", "feeling"),
    ("attract", "/əˈtrækt/", "v.", "吸引；引起", "The show attracted many visitors.", "额川克特", "society"),
    ("available", "/əˈveɪləbl/", "adj.", "可用的；有空的", "The book is available in the library.", "额韦勒布", "life"),
    ("award", "/əˈwɔːd/", "n./v.", "奖品；授予", "She won the best actress award.", "额沃德", "society"),
    ("background", "/ˈbækɡraʊnd/", "n.", "背景；经历", "Tell me about your educational background.", "拜克格朗德", "society"),
    ("balance", "/ˈbæləns/", "n./v.", "平衡；天平", "Try to keep a balance between work and rest.", "拜伦斯", "life"),
    ("barrier", "/ˈbæriə/", "n.", "障碍；屏障", "Language is not a barrier to friendship.", "拜瑞尔", "society"),
    ("behavior", "/bɪˈheɪvjə/", "n.", "行为；举止", "His behavior was very polite.", "比黑维尔", "feeling"),
    ("benefit", "/ˈbenɪfɪt/", "n./v.", "利益；受益", "Exercise benefits your health.", "拜尼菲特", "life"),
    ("boost", "/buːst/", "v./n.", "促进；提升", "Good news boosted our confidence.", "布斯特", "action"),
    ("brilliant", "/ˈbrɪliənt/", "adj.", "杰出的；灿烂的", "She gave a brilliant performance.", "布里连特", "action"),
    ("burden", "/ˈbɜːdn/", "n.", "负担；重担", "He carried the burden alone.", "伯登", "life"),
    ("campaign", "/kæmˈpeɪn/", "n./v.", "运动；战役", "They launched a health campaign.", "肯佩恩", "society"),
    ("capable", "/ˈkeɪpəbl/", "adj.", "有能力的；能干的", "He is capable of solving the problem.", "凯普布", "campus"),
    ("capacity", "/kəˈpæsəti/", "n.", "容量；能力", "The stadium has a capacity of 50,000.", "克帕西提", "campus"),
    ("challenge", "/ˈtʃælɪndʒ/", "n./v.", "挑战；质疑", "Learning a language is a big challenge.", "查林吉", "action"),
    ("circumstance", "/ˈsɜːkəmstəns/", "n.", "环境；情况", "Under no circumstances should you give up.", "瑟克姆斯丹斯", "society"),
    ("combine", "/kəmˈbaɪn/", "v.", "结合；联合", "Combine theory with practice.", "康拜恩", "action"),
    ("comfort", "/ˈkʌmfət/", "n./v.", "安慰；舒适", "Her words brought me comfort.", "康福特", "feeling"),
    ("commit", "/kəˈmɪt/", "v.", "承诺；投入；犯（罪）", "He committed himself to the project.", "克米特", "action"),
    ("compare", "/kəmˈpeə/", "v.", "比较；相比", "Don't compare yourself to others.", "康佩尔", "campus"),
    ("compensate", "/ˈkɒmpenseɪt/", "v.", "补偿；赔偿", "The company compensated for the delay.", "康彭赛特", "life"),
    ("concentrate", "/ˈkɒnsntreɪt/", "v.", "集中；专心", "I can't concentrate with the noise.", "康森垂特", "campus"),
    ("concept", "/ˈkɒnsept/", "n.", "概念；观念", "The concept is hard to explain.", "康赛普特", "campus"),
    ("confidence", "/ˈkɒnfɪdəns/", "n.", "信心；信任", "Practice builds confidence.", "康菲登斯", "feeling"),
    ("confirm", "/kənˈfɜːm/", "v.", "确认；证实", "Please confirm your reservation by email.", "康弗姆", "life"),
    ("consequence", "/ˈkɒnsɪkwəns/", "n.", "结果；后果", "Think about the consequences first.", "康西昆斯", "society"),
    ("considerable", "/kənˈsɪdərəbl/", "adj.", "相当大的；重要的", "The project requires considerable money.", "康西德勒布", "society"),
    ("consist", "/kənˈsɪst/", "v.", "由…组成；在于", "The team consists of ten members.", "康西斯特", "society"),
    ("construct", "/kənˈstrʌkt/", "v.", "建造；构建", "They constructed a new bridge.", "康斯特拉克特", "action"),
    ("consume", "/kənˈsjuːm/", "v.", "消耗；消费", "The car consumes less fuel.", "康休姆", "life"),
    ("contribution", "/ˌkɒntrɪˈbjuːʃn/", "n.", "贡献；捐献", "Thank you for your contribution.", "康特里比申", "society"),
    ("convenient", "/kənˈviːniənt/", "adj.", "方便的；便利的", "It is convenient to take the subway.", "康维尼恩特", "life"),
    ("conventional", "/kənˈvenʃənl/", "adj.", "传统的；常规的", "He prefers conventional methods.", "康文申诺", "society"),
    ("cooperate", "/kəʊˈɒpəreɪt/", "v.", "合作；配合", "The two teams cooperate closely.", "扣奥普瑞特", "society"),
    ("correspond", "/ˌkɒrəˈspɒnd/", "v.", "符合；通信", "His actions correspond with his words.", "康瑞斯庞德", "society"),
    ("critical", "/ˈkrɪtɪkl/", "adj.", "批评的；关键的", "This is a critical moment for us.", "克里提克", "society"),
    ("culture", "/ˈkʌltʃə/", "n.", "文化；修养", "I enjoy learning about foreign culture.", "卡尔彻", "society"),
    ("curiosity", "/ˌkjʊəriˈɒsəti/", "n.", "好奇心", "Children are full of curiosity.", "丘里奥塞提", "campus"),
    ("decorate", "/ˈdekəreɪt/", "v.", "装饰；布置", "We decorated the room for the party.", "戴克瑞特", "life"),
    ("definite", "/ˈdefɪnət/", "adj.", "明确的；确定的", "I need a definite answer by Friday.", "戴菲尼特", "life"),
]


def _to_dict(w: tuple) -> dict:
    return {"word": w[0], "phonetic": w[1], "pos": w[2], "meaning": w[3],
            "example": w[4], "hint": w[5], "unit": w[6]}


def all_words() -> list:
    return [_to_dict(w) for w in WORD_LIST]


def get_word(word: str) -> dict:
    for w in WORD_LIST:
        if norm(w[0]) == norm(word):
            return _to_dict(w)
    return {}


def words_by_unit(unit: str) -> list:
    if not unit or unit == "all":
        return all_words()
    return [_to_dict(w) for w in WORD_LIST if w[6] == unit]


def random_word(unit: str = "all") -> dict:
    pool = words_by_unit(unit)
    return random.choice(pool)


def quiz_options(correct: dict, n: int = 4) -> tuple:
    """生成释义选英文的四选一选项：返回 (正确词, [选项...])。"""
    pool = [w for w in WORD_LIST if w[0] != correct["word"]]
    random.shuffle(pool)
    options = [correct["word"]] + [w[0] for w in pool[:n - 1]]
    random.shuffle(options)
    return correct["word"], options


def spell_check(answer: str, word: str) -> bool:
    return norm(answer) == norm(word)


def norm(s: str) -> str:
    return (s or "").strip().lower()
