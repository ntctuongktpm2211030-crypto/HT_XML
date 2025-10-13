<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
	xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

	<xsl:output method="html" encoding="UTF-8" indent="yes"/>

	<!-- Bắt đầu từ nút gốc -->
	<xsl:template match="/">
		<html>
			<head>
				<title>Danh sách sinh viên và môn học</title>
				<style>
					table {
						border-collapse: collapse;
						width: 60%;
					}
					th, td {
						border: 1px solid black;
						padding: 6px;
						text-align: left;
					}
					th {
						background-color: #f2f2f2;
					}
				</style>
			</head>
			<body>
				<h2>Danh sách sinh viên và môn học</h2>
				<table>
					<tr>
						<th>Mã SV</th>
						<th>Họ và tên</th>
						<th>Ngày sinh</th>
						<th>Môn học</th>
					</tr>

					<!-- Lặp qua từng enrollment (môn học đăng ký) -->
					<xsl:for-each select="school/enrollment">
						<xsl:variable name="ref" select="studentRef"/>
						<tr>
							<td><xsl:value-of select="$ref"/></td>
							<td>
								<xsl:value-of select="/school/student[id=$ref]/name"/>
							</td>
							<td>
								<xsl:value-of select="/school/student[id=$ref]/date"/>
							</td>
							<td><xsl:value-of select="course"/></td>
						</tr>
					</xsl:for-each>

				</table>
			</body>
		</html>
	</xsl:template>

</xsl:stylesheet>
