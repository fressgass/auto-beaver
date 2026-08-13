       IF HR_mesg = 'ZZZ' THEN
			/*** Use the salary_amount if : Grade name == "Negotiated", salary basis is "HOURLY", and salary_amount/hourly rate is greater than out_rate **/			
			IF Grade_name = 'Negotiated'
			   AND Salary_Basis_Code = 'HOURLY'
			   AND Salary_amount> out_rate THEN
				   (
					out_rate = Salary_amount
					out_payvalue = out_rate * out_factor * out_hours
				   )