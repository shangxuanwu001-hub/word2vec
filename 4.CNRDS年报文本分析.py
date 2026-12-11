import os
import re
import xlwt
import jieba
from typing import List, Tuple, Optional


def extract_keywords(filename: str, keywords: List[str]) -> Tuple[List[int], int]:
    """
    提取单个文件中的关键词出现次数和总词数
    :param filename: 文件路径
    :param keywords: 关键词列表
    :return: (关键词计数列表, 总词数)
    """
    keyword_counts = [0] * len(keywords)
    total_words = 0

    # 支持的编码格式，优先utf-8
    encodings = ['utf-8', 'gbk']

    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as f:
                content = f.read()
            break  # 编码正确，跳出循环
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"\n读取文件 {filename} 时出错（编码{encoding}）: {str(e)}")
            return keyword_counts, total_words
    else:
        print(f"\n文件 {filename} 无法用utf-8或gbk编码打开，跳过")
        return keyword_counts, total_words

    # 预处理：去除非中文字符
    content_clean = re.sub(r'[^\u4e00-\u9fa5]', '', content)
    if not content_clean:
        print(f"\n文件 {filename} 无有效中文字符，跳过")
        return keyword_counts, total_words

    # 分词（已在外部添加关键词到jieba词典）
    words = jieba.cut(content_clean)
    words = [word.strip() for word in words if word.strip()]

    # 统计关键词出现次数
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1

    for i, keyword in enumerate(keywords):
        keyword_counts[i] = word_freq.get(keyword, 0)

    total_words = len(words)
    return keyword_counts, total_words


def count_txt_files(folder_path: str, start_year: Optional[str] = None, end_year: Optional[str] = None) -> int:
    """
    统计指定文件夹及其子文件夹中符合年份要求的所有txt文件数量
    :param folder_path: 文件夹路径
    :param start_year: 起始年份（含）
    :param end_year: 结束年份（含）
    :return: 符合条件的txt文件数
    """
    total_files = 0

    try:
        for root, dirs, files in os.walk(folder_path):
            # 过滤年份不符合的文件夹
            folder_year = get_year_from_path(root)
            if folder_year:
                if (start_year and int(folder_year) < int(start_year)) or (
                        end_year and int(folder_year) > int(end_year)):
                    dirs[:] = []  # 停止遍历该文件夹的子文件夹
                    continue

            # 统计当前文件夹下的txt文件
            for filename in files:
                if filename.endswith('.txt'):
                    # 检查文件名中的年份是否符合要求（从完整日期中提取年份）
                    file_year = get_year_from_filename(filename)
                    if not file_year:
                        file_year = folder_year  # 文件名无年份时使用文件夹年份

                    if file_year:
                        if (start_year and int(file_year) < int(start_year)) or (
                                end_year and int(file_year) > int(end_year)):
                            continue

                    total_files += 1
    except FileNotFoundError:
        print(f"错误：文件夹不存在 - {folder_path}")
    except PermissionError:
        print(f"错误：没有访问权限 - {folder_path}")
    except Exception as e:
        print(f"统计文件数量失败：{str(e)}")

    return total_files


def get_year_from_path(path: str) -> Optional[str]:
    """
    从路径中提取年份（1900-2999）
    :param path: 文件夹或文件路径
    :return: 提取到的年份字符串，未提取到返回None
    """
    match = re.search(r'[12]\d{3}', os.path.basename(path))
    return match.group(0) if match else None


def get_year_from_filename(filename: str) -> Optional[str]:
    """
    从文件名（股票代码_年-月-日.txt）的完整日期中提取年份
    :param filename: 文件名
    :return: 提取到的4位年份字符串，未提取到返回None
    """
    # 匹配格式：股票代码_年-月-日.txt（日期部分支持 年-月-日 或 年_月_日）
    match = re.match(r'^\d{6}_([12]\d{3})[-_]\d{1,2}[-_]\d{1,2}\.txt$', filename)
    return match.group(1) if match else None


def process_files(
        folder_path: str,
        keywords: List[str],
        output_excel: str,
        start_year: Optional[str] = None,
        end_year: Optional[str] = None,
        save_interval: int = 10000
) -> None:
    """
    处理指定文件夹中的txt文件（命名格式：股票代码_年-月-日.txt），提取关键词统计并保存到Excel
    :param folder_path: 根文件夹路径
    :param keywords: 关键词列表（自动去重）
    :param output_excel: 输出Excel文件路径
    :param start_year: 起始年份
    :param end_year: 结束年份
    :param save_interval: 每处理多少个文件保存一次Excel
    """
    # 关键词去重
    keywords = list(dict.fromkeys(keywords))  # 保持原有顺序去重
    print(f"关键词去重后共 {len(keywords)} 个")

    # 初始化jieba词典（只添加一次）
    for word in keywords:
        jieba.add_word(word)

    # 创建Excel工作簿
    workbook = xlwt.Workbook(encoding='utf-8')
    worksheet = workbook.add_sheet('词频统计结果')

    # 🔥 关键修改1：表头“年份”改为“日期”
    headers = ['股票代码', '公司简称', '日期', '总词数'] + keywords
    for col, header in enumerate(headers):
        worksheet.write(0, col, header)
    current_row = 1

    # 统计总文件数
    total_files = count_txt_files(folder_path, start_year, end_year)
    if total_files == 0:
        print("没有找到符合条件的txt文件，程序退出")
        return
    print(f"共找到 {total_files} 个符合条件的文件，开始处理...")

    processed_files = 0
    try:
        for root, dirs, files in os.walk(folder_path):
            # 过滤年份不符合的文件夹
            folder_year = get_year_from_path(root)
            if folder_year:
                if (start_year and int(folder_year) < int(start_year)) or (
                        end_year and int(folder_year) > int(end_year)):
                    dirs[:] = []
                    continue

            for filename in files:
                if not filename.endswith('.txt'):
                    continue

                # 🔥 关键修改2：正则捕获完整的“年-月-日”字符串（保留原分隔符）
                # 分组说明：\1=股票代码，\2=完整日期（年-月-日/年_月_日），\3=年份（用于过滤）
                file_match = re.match(r'^(\d{6})_(([12]\d{3})[-_]\d{1,2}[-_]\d{1,2})\.txt$', filename)
                if not file_match:
                    print(f"\n警告：文件名格式不符合要求（应为「股票代码_年-月-日.txt」），跳过 - {filename}")
                    continue

                stock_code = file_match.group(1)  # 第1组：股票代码（6位数字）
                full_date = file_match.group(2)  # 第2组：完整日期（如2014-12-31、2019_06_15）
                file_year = file_match.group(3)  # 第3组：年份（用于过滤）
                company_name = ""  # 文件名中无公司简称，留空

                # 验证年份是否在指定区间
                if (start_year and int(file_year) < int(start_year)) or (end_year and int(file_year) > int(end_year)):
                    continue

                # 提取关键词统计
                file_path = os.path.join(root, filename)
                keyword_counts, total_words = extract_keywords(file_path, keywords)

                # 🔥 关键修改3：Excel写入完整日期（替换原年份）
                worksheet.write(current_row, 0, stock_code)
                worksheet.write(current_row, 1, company_name)  # 无公司简称，写空字符串
                worksheet.write(current_row, 2, full_date)  # 写入完整日期
                worksheet.write(current_row, 3, total_words)
                for i, count in enumerate(keyword_counts):
                    worksheet.write(current_row, i + 4, count)
                current_row += 1

                # 更新进度
                processed_files += 1
                progress = (processed_files / total_files) * 100
                print(f"\r当前进度: {progress:.2f}% ({processed_files}/{total_files})", end='', flush=True)

                # 定期保存Excel
                if processed_files % save_interval == 0:
                    workbook.save(output_excel)
                    print(f"\n已保存进度到: {output_excel}")

    except Exception as e:
        print(f"\n处理文件时发生错误：{str(e)}")
        # 保存已处理的数据
        workbook.save(output_excel)
        print(f"已保存已处理数据到: {output_excel}")
        return

    # 最终保存
    workbook.save(output_excel)
    print(f"\n✅ 处理完成！共处理 {processed_files} 个文件")
    print(f"结果已保存到: {output_excel}")
    print("提示1：Excel中「日期」列保留了文件名中的原始格式（年-月-日或年_月_日）")
    print("提示2：Excel中「公司简称」列为空，可根据股票代码手动补充")


if __name__ == '__main__':
    # 配置参数
    KEYWORDS = [
        '生物制造','工业互联网','智能传感','原子级制造','智能机器人','人形机器人','类人机器人','智能网联汽车','电子皮肤','AIoT','EmbodiedAI','PhysicalAI','移动机器人','CV2X','V2X','无人驾驶','3DSLAM','6G','卫星互联网','太赫兹通信','量子信息','量子计算','量子测量','类脑智能','群体智能','大模型','多模态大模型','生成式人工智能','计算机视觉','自然语言处理','智能算力集群','智能芯片','类脑芯片','碳基芯片','区块链','元宇宙','虚拟现实','新型显示','数字孪生','卫星通信','5GA','5GNTN','AIRAN','AIforScience','AI4S','BraininspiredIntelligence','MultiAgent','AgenticAI','AIAgent','AIGC','NLP','NLU','AIPC','虚拟人','MicroLED','OLED','硅光','EdgeAI','超导材料','高性能碳纤维','第三代半导体','氮化镓','二维碳材料','石墨烯','智能仿生材料','固态储氢材料','芳纶','碳纳米管','GaN','SiC','碳化硅','钙钛矿','先进核能','氢能','新型储能','飞轮储能','钠离子电池','固态电池','燃料电池','绿氢','生物质能','CCUS','制氢','低空经济','飞行汽车','空天信息','商业航天','卫星制造','无人机','eVTOL','数字地球','遥感','基因编辑','细胞治疗','免疫治疗','合成生物','生物育种','类器官','再生医学','脑机接口','BrainComputerInterface','mRNA','CRISPRCas','CRISPR','CRISPRCas9','基因治疗','干细胞','转基因','蛋白组学','iPSCs','ATACseq','invivoCART']
    ROOT_FOLDER = "D:/PythonProject/管理层讨论与分析/2025/jieba"  # 年报文件夹路径
    START_YEAR = "2025"  # 起始年份（过滤用）
    END_YEAR = "2025"  # 结束年份（过滤用）
    OUTPUT_EXCEL = "C:/Users/19851/Desktop/CMDA年报文本分析结果_2025.xlsx"  # 输出Excel路径
    SAVE_INTERVAL = 10000  # 每处理10000个文件保存一次

    # 参数验证
    try:
        if START_YEAR and END_YEAR and int(START_YEAR) > int(END_YEAR):
            raise ValueError("起始年份不能大于结束年份")
        if not os.path.exists(ROOT_FOLDER):
            raise FileNotFoundError(f"根文件夹不存在：{ROOT_FOLDER}")

        # 开始处理
        process_files(
            folder_path=ROOT_FOLDER,
            keywords=KEYWORDS,
            output_excel=OUTPUT_EXCEL,
            start_year=START_YEAR,
            end_year=END_YEAR,
            save_interval=SAVE_INTERVAL
        )
    except Exception as e:
        print(f"❌ 程序启动失败：{str(e)}")
