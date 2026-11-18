# Tính tay ECODBackground: dữ liệu không đơn điệu, có giá trị trùng

Ví dụ này triển khai từng phép tính của tài liệu **ECOD_Hieu_chinh_nen_hai_duoi.pdf**: ECDF hai đuôi có làm trơn, seed để chia nhóm, hiệu chỉnh theo nền rồi tổng hợp bằng trọng số học từ train. Công thức và API tổng quát nằm trong [ECODBackground](ecod-background.md); phương pháp gốc được trình bày riêng trong [ECODPaper](ecod-paper.md).

Toàn bộ ví dụ dùng **train làm tập tham chiếu cố định** (`reference_mode="train"`). Khi chấm một truy vấn mới, không ghép truy vấn vào train, không tính lại skewness, seed, phân vị, nhóm hoặc trọng số. Nhóm nghi ngờ $A$ là nhóm do seed tạo ra, không phải nhãn ngoại lệ thật; $N$ là phần bù dùng để ước lượng nền.

Các bảng thường hiển thị 12 chữ số sau dấu chấm để dễ đọc. Các logarit, phân vị, phép so sánh và kiểm tra tie dùng giá trị đầy đủ trước khi làm tròn. Ký hiệu `=` trong bước biến đổi chính xác và `≈` ở kết quả thập phân giúp phân biệt hai việc này. Script độc lập ở cuối bài dùng chính dữ liệu được ghi dưới đây, không cần PDF hoặc script ở ổ D.

## 1. Dữ liệu và quy ước

Có $n=10$ hàng, $d=2$ đặc trưng; chỉ số hàng trong bài bắt đầu từ 1. Thứ tự hàng cố ý không tăng hoặc giảm theo cột. Giá trị $x_1=2$ xuất hiện ở hai hàng 4 và 10.

| Hàng $i$ | $x_{i1}$ | $x_{i2}$ |
| --- | --- | --- |
| 1 | 0 | 3 |
| 2 | 100 | -80 |
| 3 | -3 | -2 |
| 4 | 2 | -4 |
| 5 | -1 | 1 |
| 6 | 80 | -100 |
| 7 | 4 | -1 |
| 8 | -2 | 0 |
| 9 | 1 | 2 |
| 10 | 2 | -3 |

Sắp xếp riêng từng cột, vẫn giữ các bản sao:

$$
x_{\cdot1}^{\uparrow}=(-3,-2,-1,0,1,2,2,4,80,100),
$$
$$
x_{\cdot2}^{\uparrow}=(-100,-80,-4,-3,-2,-1,0,1,2,3).
$$

Mọi phép đếm đều **bao gồm dấu bằng**:

$$
c^L_{ij}=\#\{k:x_{kj}\le x_{ij}\},\qquad
c^R_{ij}=\#\{k:x_{kj}\ge x_{ij}\}.
$$

Công thức làm trơn của ví dụ là

$$
F^L_{ij}=\frac{c^L_{ij}+1}{n+1}=\frac{c^L_{ij}+1}{11},\qquad
F^R_{ij}=\frac{c^R_{ij}+1}{11}.
$$

Cả hai đuôi được đếm trực tiếp; không suy ra đuôi phải bằng $1-F^L$. Chẳng hạn ở giá trị trùng $x_1=2$, cả hai bản sao đều được tính trong mỗi đuôi.

## 2. Trung bình, moment và skewness

Trung bình hai cột được tính từ toàn bộ 10 hàng:

$$
\bar x_1=\frac{0+100+(-3)+2+(-1)+80+4+(-2)+1+2}{10}
=\frac{183}{10}=18.3,
$$
$$
\bar x_2=\frac{3+(-80)+(-2)+(-4)+1+(-100)+(-1)+0+2+(-3)}{10}
=\frac{-184}{10}=-18.4.
$$

Đặt $\delta_{ij}=x_{ij}-\bar x_j$. Sau đây là từng số hạng trước khi cộng moment; với dữ liệu này, các giá trị trong hai bảng là các số thập phân hữu hạn chính xác.

### Cột 1

| Hàng | $\delta_{ij}$ | $\delta_{ij}^2$ | $\delta_{ij}^3$ |
| --- | --- | --- | --- |
| 1 | $0-(18.3)=-18.3$ | 334.89 | -6128.487 |
| 2 | $100-(18.3)=81.7$ | 6674.89 | 545338.513 |
| 3 | $-3-(18.3)=-21.3$ | 453.69 | -9663.597 |
| 4 | $2-(18.3)=-16.3$ | 265.69 | -4330.747 |
| 5 | $-1-(18.3)=-19.3$ | 372.49 | -7189.057 |
| 6 | $80-(18.3)=61.7$ | 3806.89 | 234885.113 |
| 7 | $4-(18.3)=-14.3$ | 204.49 | -2924.207 |
| 8 | $-2-(18.3)=-20.3$ | 412.09 | -8365.427 |
| 9 | $1-(18.3)=-17.3$ | 299.29 | -5177.717 |
| 10 | $2-(18.3)=-16.3$ | 265.69 | -4330.747 |
| Tổng | 0.0 | 13090.10 | 732113.640 |

### Cột 2

| Hàng | $\delta_{ij}$ | $\delta_{ij}^2$ | $\delta_{ij}^3$ |
| --- | --- | --- | --- |
| 1 | $3-(-18.4)=21.4$ | 457.96 | 9800.344 |
| 2 | $-80-(-18.4)=-61.6$ | 3794.56 | -233744.896 |
| 3 | $-2-(-18.4)=16.4$ | 268.96 | 4410.944 |
| 4 | $-4-(-18.4)=14.4$ | 207.36 | 2985.984 |
| 5 | $1-(-18.4)=19.4$ | 376.36 | 7301.384 |
| 6 | $-100-(-18.4)=-81.6$ | 6658.56 | -543338.496 |
| 7 | $-1-(-18.4)=17.4$ | 302.76 | 5268.024 |
| 8 | $0-(-18.4)=18.4$ | 338.56 | 6229.504 |
| 9 | $2-(-18.4)=20.4$ | 416.16 | 8489.664 |
| 10 | $-3-(-18.4)=15.4$ | 237.16 | 3652.264 |
| Tổng | 0.0 | 13058.40 | -728945.280 |

Dùng phương sai mẫu ở mẫu số của hệ số skewness:

$$
s_j^2=\frac{\sum_i\delta_{ij}^2}{n-1},\qquad
m_{3,j}=\frac{\sum_i\delta_{ij}^3}{n},\qquad
\gamma_j=\frac{m_{3,j}}{(s_j^2)^{3/2}}.
$$

Thay đầy đủ số của cột 1:

$$
s_1^2=\frac{13090.10}{9}\approx1454.455555555556,
\qquad m_{3,1}=\frac{732113.640}{10}=73211.364,
$$
$$
(s_1^2)^{3/2}=\left(\frac{13090.10}{9}\right)^{3/2}
\approx55469.04417069793,
$$
$$
\gamma_1=\frac{73211.364}{(13090.10/9)^{3/2}}
\approx1.3198598442529974>0.
$$

Tương tự, thay đầy đủ số của cột 2:

$$
s_2^2=\frac{13058.40}{9}\approx1450.933333333333,
\qquad m_{3,2}=\frac{-728945.280}{10}=-72894.528,
$$
$$
(s_2^2)^{3/2}=\left(\frac{13058.40}{9}\right)^{3/2}
\approx55267.67400702123,
$$
$$
\gamma_2=\frac{-72894.528}{(13058.40/9)^{3/2}}
\approx-1.3189360563779007<0.
$$

Vậy cả hai cột đều có skewness khác 0. Ở bước seed của mô hình này, mỗi cột có skewness khác 0 dùng $\max(L,R)$; cột có skewness **đúng bằng 0** dùng $L+R$. Ví dụ hiện tại áp dụng nhánh $\max$ cho cả hai cột. Các trường hợp cột hằng, skewness bằng 0 và fallback được mô tả trong [tài liệu phương pháp](ecod-background.md) và kiểm tra riêng trong [test_ecod_background.py](../tests/test_ecod_background.py).

## 3. Từng phép đếm và ECDF có làm trơn

Mẫu số của mọi phân số dưới đây là $n+1=11$. Cột $F^L$ lấy tử số $c^L+1$; cột $F^R$ lấy tử số $c^R+1$. Ví dụ hàng 4, cột 1 có 7 giá trị không lớn hơn 2 và 5 giá trị không nhỏ hơn 2, nên $F^L=(7+1)/11=8/11$, $F^R=(5+1)/11=6/11$. Hàng 10 có cùng kết quả vì cũng bằng 2.

### Cột 1

| Hàng | Giá trị | $c^L$ | $c^R$ | $F^L$ | $F^R$ |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 4 | 7 | $(4+1)/11=5/11$ | $(7+1)/11=8/11$ |
| 2 | 100 | 10 | 1 | $(10+1)/11=11/11$ | $(1+1)/11=2/11$ |
| 3 | -3 | 1 | 10 | $(1+1)/11=2/11$ | $(10+1)/11=11/11$ |
| 4 | 2 | 7 | 5 | $(7+1)/11=8/11$ | $(5+1)/11=6/11$ |
| 5 | -1 | 3 | 8 | $(3+1)/11=4/11$ | $(8+1)/11=9/11$ |
| 6 | 80 | 9 | 2 | $(9+1)/11=10/11$ | $(2+1)/11=3/11$ |
| 7 | 4 | 8 | 3 | $(8+1)/11=9/11$ | $(3+1)/11=4/11$ |
| 8 | -2 | 2 | 9 | $(2+1)/11=3/11$ | $(9+1)/11=10/11$ |
| 9 | 1 | 5 | 6 | $(5+1)/11=6/11$ | $(6+1)/11=7/11$ |
| 10 | 2 | 7 | 5 | $(7+1)/11=8/11$ | $(5+1)/11=6/11$ |

### Cột 2

| Hàng | Giá trị | $c^L$ | $c^R$ | $F^L$ | $F^R$ |
| --- | --- | --- | --- | --- | --- |
| 1 | 3 | 10 | 1 | $(10+1)/11=11/11$ | $(1+1)/11=2/11$ |
| 2 | -80 | 2 | 9 | $(2+1)/11=3/11$ | $(9+1)/11=10/11$ |
| 3 | -2 | 5 | 6 | $(5+1)/11=6/11$ | $(6+1)/11=7/11$ |
| 4 | -4 | 3 | 8 | $(3+1)/11=4/11$ | $(8+1)/11=9/11$ |
| 5 | 1 | 8 | 3 | $(8+1)/11=9/11$ | $(3+1)/11=4/11$ |
| 6 | -100 | 1 | 10 | $(1+1)/11=2/11$ | $(10+1)/11=11/11$ |
| 7 | -1 | 6 | 5 | $(6+1)/11=7/11$ | $(5+1)/11=6/11$ |
| 8 | 0 | 7 | 4 | $(7+1)/11=8/11$ | $(4+1)/11=5/11$ |
| 9 | 2 | 9 | 2 | $(9+1)/11=10/11$ | $(2+1)/11=3/11$ |
| 10 | -3 | 4 | 7 | $(4+1)/11=5/11$ | $(7+1)/11=8/11$ |

Hai phân số $11/11$ bằng 1. Đuôi của một cực trị nằm trong train vẫn có ít nhất một điểm được đếm, vì vậy xác suất nhỏ nhất ở bảng train là $(1+1)/11=2/11$. Một truy vấn nằm hẳn ngoài miền train có thể có count bằng 0 và xác suất $1/11$; bước 8 sẽ tính trường hợp đó.

## 4. Đổi từng xác suất thành điểm đuôi

Dùng logarit tự nhiên:

$$
L_{ij}=-\ln F^L_{ij}=\ln\frac{11}{c^L_{ij}+1},\qquad
R_{ij}=-\ln F^R_{ij}=\ln\frac{11}{c^R_{ij}+1}.
$$

Để viết gọn mà vẫn giữ nguyên các biểu thức chính xác, đặt
$\ell_k=\ln(11/k)=-\ln(k/11)$. Toàn bộ các giá trị cần dùng là:

| $k$ | $\ell_k$ chính xác | $\ell_k$ xấp xỉ |
| --- | --- | --- |
| 1 | $\ln(11/1)$ | 2.397895272798 |
| 2 | $\ln(11/2)$ | 1.704748092238 |
| 3 | $\ln(11/3)$ | 1.299282984130 |
| 4 | $\ln(11/4)$ | 1.011600911678 |
| 5 | $\ln(11/5)$ | 0.788457360364 |
| 6 | $\ln(11/6)$ | 0.606135803570 |
| 7 | $\ln(11/7)$ | 0.451985123743 |
| 8 | $\ln(11/8)$ | 0.318453731119 |
| 9 | $\ln(11/9)$ | 0.200670695462 |
| 10 | $\ln(11/10)$ | 0.095310179804 |
| 11 | $\ln(11/11)$ | 0.000000000000 |

Thay tử số từ bảng ECDF vào từng ô; ví dụ $L_{11}=\ell_5$, $R_{11}=\ell_8$.

| Hàng | $L_{i1}$ | $R_{i1}$ | $L_{i2}$ | $R_{i2}$ |
| --- | --- | --- | --- | --- |
| 1 | $\ell_{5}\approx0.788457360364$ | $\ell_{8}\approx0.318453731119$ | $\ell_{11}\approx0.000000000000$ | $\ell_{2}\approx1.704748092238$ |
| 2 | $\ell_{11}\approx0.000000000000$ | $\ell_{2}\approx1.704748092238$ | $\ell_{3}\approx1.299282984130$ | $\ell_{10}\approx0.095310179804$ |
| 3 | $\ell_{2}\approx1.704748092238$ | $\ell_{11}\approx0.000000000000$ | $\ell_{6}\approx0.606135803570$ | $\ell_{7}\approx0.451985123743$ |
| 4 | $\ell_{8}\approx0.318453731119$ | $\ell_{6}\approx0.606135803570$ | $\ell_{4}\approx1.011600911678$ | $\ell_{9}\approx0.200670695462$ |
| 5 | $\ell_{4}\approx1.011600911678$ | $\ell_{9}\approx0.200670695462$ | $\ell_{9}\approx0.200670695462$ | $\ell_{4}\approx1.011600911678$ |
| 6 | $\ell_{10}\approx0.095310179804$ | $\ell_{3}\approx1.299282984130$ | $\ell_{2}\approx1.704748092238$ | $\ell_{11}\approx0.000000000000$ |
| 7 | $\ell_{9}\approx0.200670695462$ | $\ell_{4}\approx1.011600911678$ | $\ell_{7}\approx0.451985123743$ | $\ell_{6}\approx0.606135803570$ |
| 8 | $\ell_{3}\approx1.299282984130$ | $\ell_{10}\approx0.095310179804$ | $\ell_{8}\approx0.318453731119$ | $\ell_{5}\approx0.788457360364$ |
| 9 | $\ell_{6}\approx0.606135803570$ | $\ell_{7}\approx0.451985123743$ | $\ell_{10}\approx0.095310179804$ | $\ell_{3}\approx1.299282984130$ |
| 10 | $\ell_{8}\approx0.318453731119$ | $\ell_{6}\approx0.606135803570$ | $\ell_{5}\approx0.788457360364$ | $\ell_{8}\approx0.318453731119$ |

Chẳng hạn $\ell_{11}=\ln1=0$. Các điểm đuôi không âm; xác suất càng nhỏ thì điểm đuôi càng lớn.

## 5. Từng đóng góp seed, phân vị và hai nhóm

Do $\gamma_1\ne0$ và $\gamma_2\ne0$, đặt

$$
b_{ij}=\max(L_{ij},R_{ij}),\qquad e_i=b_{i1}+b_{i2}.
$$

Sau đây là phép lấy max cho từng cột và phép cộng seed cho từng hàng:

| Hàng | $b_{i1}$ | $b_{i2}$ | $e_i$ |
| --- | --- | --- | --- |
| 1 | $\max(\ell_{5},\ell_{8})=\ell_{5}\approx0.788457360364$ | $\max(\ell_{11},\ell_{2})=\ell_{2}\approx1.704748092238$ | $0.788457360364+1.704748092238\approx2.493205452603$ |
| 2 | $\max(\ell_{11},\ell_{2})=\ell_{2}\approx1.704748092238$ | $\max(\ell_{3},\ell_{10})=\ell_{3}\approx1.299282984130$ | $1.704748092238+1.299282984130\approx3.004031076369$ |
| 3 | $\max(\ell_{2},\ell_{11})=\ell_{2}\approx1.704748092238$ | $\max(\ell_{6},\ell_{7})=\ell_{6}\approx0.606135803570$ | $1.704748092238+0.606135803570\approx2.310883895809$ |
| 4 | $\max(\ell_{8},\ell_{6})=\ell_{6}\approx0.606135803570$ | $\max(\ell_{4},\ell_{9})=\ell_{4}\approx1.011600911678$ | $0.606135803570+1.011600911678\approx1.617736715249$ |
| 5 | $\max(\ell_{4},\ell_{9})=\ell_{4}\approx1.011600911678$ | $\max(\ell_{9},\ell_{4})=\ell_{4}\approx1.011600911678$ | $1.011600911678+1.011600911678\approx2.023201823357$ |
| 6 | $\max(\ell_{10},\ell_{3})=\ell_{3}\approx1.299282984130$ | $\max(\ell_{2},\ell_{11})=\ell_{2}\approx1.704748092238$ | $1.299282984130+1.704748092238\approx3.004031076369$ |
| 7 | $\max(\ell_{9},\ell_{4})=\ell_{4}\approx1.011600911678$ | $\max(\ell_{7},\ell_{6})=\ell_{6}\approx0.606135803570$ | $1.011600911678+0.606135803570\approx1.617736715249$ |
| 8 | $\max(\ell_{3},\ell_{10})=\ell_{3}\approx1.299282984130$ | $\max(\ell_{8},\ell_{5})=\ell_{5}\approx0.788457360364$ | $1.299282984130+0.788457360364\approx2.087740344495$ |
| 9 | $\max(\ell_{6},\ell_{7})=\ell_{6}\approx0.606135803570$ | $\max(\ell_{10},\ell_{3})=\ell_{3}\approx1.299282984130$ | $0.606135803570+1.299282984130\approx1.905418787701$ |
| 10 | $\max(\ell_{8},\ell_{6})=\ell_{6}\approx0.606135803570$ | $\max(\ell_{5},\ell_{8})=\ell_{5}\approx0.788457360364$ | $0.606135803570+0.788457360364\approx1.394593163935$ |

Đặc biệt, hai seed lớn nhất bằng nhau theo biểu thức chính xác:

$$
e_2=\ell_2+\ell_3
=\ln(11/2)+\ln(11/3)
=\ln(121/6)
=e_6.
$$

Đây không phải tie tạo ra bởi việc làm tròn số hiển thị. Sắp xếp tăng dần seed, với $e_{(r)}$ dùng thứ hạng bắt đầu từ 1:

| Thứ hạng $r$ | Hàng gốc | $e_{(r)}$ xấp xỉ |
| --- | --- | --- |
| 1 | 10 | 1.3945931639345859 |
| 2 | 4 | 1.6177367152487956 |
| 3 | 7 | 1.6177367152487956 |
| 4 | 9 | 1.9054187877005764 |
| 5 | 5 | 2.0232018233569597 |
| 6 | 8 | 2.0877403444945308 |
| 7 | 3 | 2.310883895808741 |
| 8 | 1 | 2.4932054526026954 |
| 9 | 2 | 3.0040310763686859 |
| 10 | 6 | 3.0040310763686859 |

Phân vị 0.9 dùng nội suy tuyến tính. Vị trí bắt đầu từ 0 là

$$
h=(n-1)\,0.9=9\times0.9=8.1,\quad
\lfloor h\rfloor=8,\quad \lceil h\rceil=9,\quad h-\lfloor h\rfloor=0.1.
$$

Vị trí 8 và 9 tương ứng với thứ hạng 9 và 10 trong bảng, nên

$$
q_{0.9}=e_{(9)}+0.1\,[e_{(10)}-e_{(9)}]
$$
$$
=\ln(121/6)+0.1\,[\ln(121/6)-\ln(121/6)]
=\ln(121/6)\approx3.004031076368686.
$$

Dùng phép so sánh bao gồm bằng $e_i\ge q_{0.9}$ trên số chưa làm tròn:

$$
A=\{2,6\},\quad |A|=2;\qquad
N=\{1,3,4,5,7,8,9,10\},\quad |N|=8.
$$

Không hàng nào trong $N$ đạt ngưỡng. Quy tắc fallback là: nếu $|A|<2$ **hoặc** $|N|<3$, dùng $w^L_j=w^R_j=0.5$. Ở đây cả hai điều kiện đều sai, nên thực sự học trọng số.

Với một ví dụ chỉ có 8–10 hàng và hai seed cao nhất khác nhau, phân vị 0.9 tuyến tính thường nằm giữa hai seed đó, làm $A$ chỉ có một hàng và kích hoạt fallback. Ví dụ này cố ý tạo **hai hàng khác nhau cùng seed cao nhất**, để minh họa đầy đủ bước hiệu chỉnh theo nền thay vì chỉ nhận trọng số trung tính.

## 6. Từng trung bình nhóm, alpha và trọng số

Với mỗi cột $j$, cần đủ bốn trung bình:

$$
\mu^L_{A,j}=\frac{\sum_{i\in A}L_{ij}}{2},\quad
\mu^R_{A,j}=\frac{\sum_{i\in A}R_{ij}}{2},\quad
\mu^L_{N,j}=\frac{\sum_{i\in N}L_{ij}}{8},\quad
\mu^R_{N,j}=\frac{\sum_{i\in N}R_{ij}}{8}.
$$

Ở mỗi tổng bên dưới, các số hạng của $A$ theo thứ tự hàng $(2,6)$, còn của $N$ theo $(1,3,4,5,7,8,9,10)$. Không lược bỏ số hạng bằng 0.

### Cột 1

$$
\mu^L_{A,1}
=\frac{\ell_{11}+\ell_{10}}{2}
$$
$$
\approx\frac{0.000000000000+0.095310179804}{2}
\approx 0.047655089902162447.
$$

$$
\mu^R_{A,1}
=\frac{\ell_{2}+\ell_{3}}{2}
$$
$$
\approx\frac{1.704748092238+1.299282984130}{2}
\approx 1.502015538184343.
$$

$$
\mu^L_{N,1}
=\frac{\ell_{5}+\ell_{2}+\ell_{8}+\ell_{4}+\ell_{9}+\ell_{3}+\ell_{6}+\ell_{8}}{8}
$$
$$
\approx\frac{0.788457360364+1.704748092238+0.318453731119+1.011600911678+0.200670695462+1.299282984130+0.606135803570+0.318453731119}{8}
\approx 0.78097541371012147.
$$

$$
\mu^R_{N,1}
=\frac{\ell_{8}+\ell_{11}+\ell_{6}+\ell_{9}+\ell_{4}+\ell_{10}+\ell_{7}+\ell_{6}}{8}
$$
$$
\approx\frac{0.318453731119+0.000000000000+0.606135803570+0.200670695462+1.011600911678+0.095310179804+0.451985123743+0.606135803570}{8}
\approx 0.41128653111839736.
$$

### Cột 2

$$
\mu^L_{A,2}
=\frac{\ell_{3}+\ell_{2}}{2}
$$
$$
\approx\frac{1.299282984130+1.704748092238}{2}
\approx 1.502015538184343.
$$

$$
\mu^R_{A,2}
=\frac{\ell_{10}+\ell_{11}}{2}
$$
$$
\approx\frac{0.095310179804+0.000000000000}{2}
\approx 0.047655089902162447.
$$

$$
\mu^L_{N,2}
=\frac{\ell_{11}+\ell_{6}+\ell_{4}+\ell_{9}+\ell_{7}+\ell_{8}+\ell_{10}+\ell_{5}}{8}
$$
$$
\approx\frac{0.000000000000+0.606135803570+1.011600911678+0.200670695462+0.451985123743+0.318453731119+0.095310179804+0.788457360364}{8}
\approx 0.43407672571764166.
$$

$$
\mu^R_{N,2}
=\frac{\ell_{2}+\ell_{7}+\ell_{9}+\ell_{4}+\ell_{6}+\ell_{5}+\ell_{3}+\ell_{8}}{8}
$$
$$
\approx\frac{1.704748092238+0.451985123743+0.200670695462+1.011600911678+0.606135803570+0.788457360364+1.299282984130+0.318453731119}{8}
\approx 0.79766683778818681.
$$

Giữ $\varepsilon=10^{-12}$ ở **cả tử lẫn mẫu** của từng tỉ số:

$$
\alpha^L_j=\frac{\mu^L_{A,j}+\varepsilon}{\mu^L_{N,j}+\varepsilon},\qquad
\alpha^R_j=\frac{\mu^R_{A,j}+\varepsilon}{\mu^R_{N,j}+\varepsilon},
$$
$$
w^L_j=\frac{\alpha^L_j}{\alpha^L_j+\alpha^R_j},\qquad
w^R_j=1-w^L_j.
$$

Các số được thế dưới đây hiển thị đủ chữ số của giá trị float dùng trong script; không thay $\varepsilon$ bằng 0 để rút gọn.

### Tỉ số và trọng số cột 1

$$
\alpha^L_1
=\frac{0.047655089902162447+10^{-12}}{0.78097541371012147+10^{-12}}
\approx0.061019961789462687,
$$
$$
\alpha^R_1
=\frac{1.502015538184343+10^{-12}}{0.41128653111839736+10^{-12}}
\approx3.6519930134772753,
$$
$$
w^L_1
=\frac{0.061019961789462687}{0.061019961789462687+3.6519930134772753}
\approx0.016434082562040896,
$$
$$
w^R_1=1-0.016434082562040896\approx0.98356591743795907.
$$

### Tỉ số và trọng số cột 2

$$
\alpha^L_2
=\frac{1.502015538184343+10^{-12}}{0.43407672571764166+10^{-12}}
\approx3.4602535662299347,
$$
$$
\alpha^R_2
=\frac{0.047655089902162447+10^{-12}}{0.79766683778818681+10^{-12}}
\approx0.059743100308950137,
$$
$$
w^L_2
=\frac{3.4602535662299347}{3.4602535662299347+0.059743100308950137}
\approx0.98302751224827323,
$$
$$
w^R_2=1-0.98302751224827323\approx0.016972487751726772.
$$

Kết quả: cột 1 nhận trọng số lớn cho đuôi phải, còn cột 2 nhận trọng số lớn cho đuôi trái. Điều này đi theo mức tăng tương đối của các điểm đuôi trong $A$ so với $N$.

Trong mã, [tài liệu phương pháp](ecod-background.md) cũng mô tả dạng nhân chéo tương đương để tính trọng số ổn định. Hai dạng giữ cùng $\varepsilon$; sai khác cuối cùng do phép toán dấu phẩy động được kiểm tra với sai số tuyệt đối $10^{-12}$.

## 7. Từng tích có trọng số và điểm cuối cùng

Đóng góp của cột $j$ và điểm tổng là

$$
C_{ij}=w^L_jL_{ij}+w^R_jR_{ij},\qquad
s_i=C_{i1}+C_{i2}.
$$

Mỗi ô sau thay cả hai điểm đuôi và hai trọng số. Các tích/cộng thực tế dùng giá trị đầy đủ; kết quả dưới đây được làm tròn khi trình bày.

### Đóng góp cột 1

| Hàng | Thay số vào $w^L L+w^R R$ | $C_{ij}$ xấp xỉ |
| --- | --- | --- |
| 1 | $0.016434082562040896\times0.788457360364+0.98356591743795907\times0.318453731119$ | $0.326177809566$ |
| 2 | $0.016434082562040896\times0.000000000000+0.98356591743795907\times1.704748092238$ | $1.676732121343$ |
| 3 | $0.016434082562040896\times1.704748092238+0.98356591743795907\times0.000000000000$ | $0.028015970895$ |
| 4 | $0.016434082562040896\times0.318453731119+0.98356591743795907\times0.606135803570$ | $0.601408012640$ |
| 5 | $0.016434082562040896\times1.011600911678+0.98356591743795907\times0.200670695462$ | $0.213997589588$ |
| 6 | $0.016434082562040896\times0.095310179804+0.98356591743795907\times1.299282984130$ | $1.279496795662$ |
| 7 | $0.016434082562040896\times0.200670695462+0.98356591743795907\times1.011600911678$ | $0.998274017553$ |
| 8 | $0.016434082562040896\times1.299282984130+0.98356591743795907\times0.095310179804$ | $0.115096368273$ |
| 9 | $0.016434082562040896\times0.606135803570+0.98356591743795907\times0.451985123743$ | $0.454518448742$ |
| 10 | $0.016434082562040896\times0.318453731119+0.98356591743795907\times0.606135803570$ | $0.601408012640$ |

### Đóng góp cột 2

| Hàng | Thay số vào $w^L L+w^R R$ | $C_{ij}$ xấp xỉ |
| --- | --- | --- |
| 1 | $0.98302751224827323\times0.000000000000+0.016972487751726772\times1.704748092238$ | $0.028933816115$ |
| 2 | $0.98302751224827323\times1.299282984130+0.016972487751726772\times0.095310179804$ | $1.278848570455$ |
| 3 | $0.98302751224827323\times0.606135803570+0.016972487751726772\times0.451985123743$ | $0.603519483045$ |
| 4 | $0.98302751224827323\times1.011600911678+0.016972487751726772\times0.200670695462$ | $0.997837408516$ |
| 5 | $0.98302751224827323\times0.200670695462+0.016972487751726772\times1.011600911678$ | $0.214434198624$ |
| 6 | $0.98302751224827323\times1.704748092238+0.016972487751726772\times0.000000000000$ | $1.675814276123$ |
| 7 | $0.98302751224827323\times0.451985123743+0.016972487751726772\times0.606135803570$ | $0.454601444268$ |
| 8 | $0.98302751224827323\times0.318453731119+0.016972487751726772\times0.788457360364$ | $0.326430861959$ |
| 9 | $0.98302751224827323\times0.095310179804+0.016972487751726772\times1.299282984130$ | $0.115744593479$ |
| 10 | $0.98302751224827323\times0.788457360364+0.016972487751726772\times0.318453731119$ | $0.780480229524$ |

### Cộng hai đóng góp cho đủ 10 hàng

| Hàng | $s_i=C_{i1}+C_{i2}$ |
| --- | --- |
| 1 | $0.326177809566+0.028933816115\approx0.355111625681$ |
| 2 | $1.676732121343+1.278848570455\approx2.955580691799$ |
| 3 | $0.028015970895+0.603519483045\approx0.631535453940$ |
| 4 | $0.601408012640+0.997837408516\approx1.599245421156$ |
| 5 | $0.213997589588+0.214434198624\approx0.428431788212$ |
| 6 | $1.279496795662+1.675814276123\approx2.955311071785$ |
| 7 | $0.998274017553+0.454601444268\approx1.452875461821$ |
| 8 | $0.115096368273+0.326430861959\approx0.441527230232$ |
| 9 | $0.454518448742+0.115744593479\approx0.570263042221$ |
| 10 | $0.601408012640+0.780480229524\approx1.381888242164$ |

Điểm càng lớn nghĩa là mẫu càng bất thường theo mô hình đã fit. Hai hàng 2 và 6 có seed bằng nhau, nhưng điểm có trọng số hơi khác nhau vì hai cột có các trọng số học được khác nhau. Điểm seed chỉ dùng để tạo nhóm, còn $s_i$ mới là điểm cuối cùng của `decision_function`.

## 8. Truy vấn nằm ngoài miền train

Sau khi fit đúng 10 hàng trên, chấm $z=(1000,-1000)$ với cùng train tham chiếu. Không thêm $z$ vào mẫu số và không học lại trọng số.

- Cột 1: cả 10 giá trị train không lớn hơn 1000, không giá trị nào không nhỏ hơn 1000; vậy $c^L=10$, $c^R=0$.
- Cột 2: không giá trị train nào không lớn hơn $-1000$, cả 10 giá trị không nhỏ hơn $-1000$; vậy $c^L=0$, $c^R=10$.

Thay vào đúng công thức làm trơn:

$$
F^L(z)=\left(\frac{10+1}{11},\frac{0+1}{11}\right)
=\left(1,\frac1{11}\right),
$$
$$
F^R(z)=\left(\frac{0+1}{11},\frac{10+1}{11}\right)
=\left(\frac1{11},1\right).
$$

Vì $-\ln1=0$, $-\ln(1/11)=\ln11\approx2.397895272798371$:

$$
L(z)=(0,\ln11),\qquad R(z)=(\ln11,0).
$$

Đóng góp từng cột:

$$
C_1(z)=0.016434082562040896\times0+0.98356591743795907\times\ln11
\approx2.3584880639100745,
$$
$$
C_2(z)=0.98302751224827323\times\ln11+0.016972487751726772\times0
\approx2.3571970246508767.
$$

Điểm cuối cùng:

$$
s(z)=C_1(z)+C_2(z)
\approx2.3584880639100745+2.3571970246508767
\approx4.715685088560952.
$$

Tất cả xác suất đều dương nhờ làm trơn, nên không xuất hiện $\ln0$. Dữ liệu train, hai nhóm và các trọng số sau lần chấm này vẫn giữ nguyên.

## 9. Chạy lại và đối chiếu với mô hình

Chạy từ thư mục gốc repository `ecod-lab03`. Chỉ cần NumPy >= 1.22 và mã model trong repository; không cần `ECOD_Hieu_chinh_nen_hai_duoi.pdf` hoặc đường dẫn dữ liệu riêng nào.

PowerShell:

```powershell
$env:PYTHONPATH = 'src'
python tests/ecod_background_example.py
```

Bash:

```bash
PYTHONPATH=src python tests/ecod_background_example.py
```

[Script ecod_background_example.py](../tests/ecod_background_example.py) tự tính bằng phép đếm scalar, `math.log` và các vòng lặp, rồi đối chiếu với `ECODBackground`. Oracle tính tay không gọi helper của mô hình để lấy các giá trị kỳ vọng. Script đối chiếu xác suất, điểm đuôi, skewness, seed, phân vị, các nhóm, bốn trung bình nhóm, alpha, trọng số, đóng góp từng cột, điểm train và truy vấn ngoài miền.

Một vài kết quả để nhận diện đúng lần chạy:

```text
q90=3.004031076369; A=[2, 6]; N=[1, 3, 4, 5, 7, 8, 9, 10]
row= 1: 0.326177809566 + 0.028933816115 = 0.355111625681
row= 2: 1.676732121343 + 1.278848570455 = 2.955580691799
row= 6: 1.279496795662 + 1.675814276123 = 2.955311071785
query=[1000,-1000], F_L=[1,1/11], F_R=[1/11,1], score=4.715685088561
```

Dòng cuối phải là:

```text
PASS: all intermediate values and final scores match ECODBackground (atol=1e-12).
```

Các kiểm thử tổng quát nằm trong [test_ecod_background.py](../tests/test_ecod_background.py). Xem [ECODBackground](ecod-background.md) để biết đầy đủ cấu hình và thuộc tính; xem [ECODPaper](ecod-paper.md) cho công thức gốc. Các thang điểm thô giữa hai phương pháp có công thức khác nhau; muốn so sánh chất lượng phát hiện cần đánh giá trên cùng giao thức và nhãn kiểm thử, không chỉ so độ lớn của điểm.
