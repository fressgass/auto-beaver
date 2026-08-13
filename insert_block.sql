IF HR_mesg <> 'ZZZ' THEN
		(
			/*** Use the salary_amount if : Grade name == "Negotiated", salary basis is "HOURLLY", and salary_amount/hourly rate is greater than out_rate ***/           
			IF Grade_name = 'BTU NEGOTIATED'
			   AND Salary_Basis_Code = 'HOURLY'
			   AND Salary_amount> out_rate THEN
				   (
					out_rate = Salary_amount
					out_payvalue = out_rate * out_factor * out_hours
				   )
			/** ELSE: leave out_rate and out_payvalue as-is; ie, no override by the Negotiated rate **/
		)